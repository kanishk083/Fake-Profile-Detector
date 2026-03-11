"""
src/features/extractor.py
-------------------------
Converts a raw social media profile + post history into a
numerical feature vector for the bot classifier.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import List, Optional

import numpy as np
import pandas as pd


# ── Data contracts ────────────────────────────────────────────────────────────

@dataclass
class RawProfile:
    """Everything you'd get from a platform API for one account."""
    user_id: str
    created_at: datetime
    screen_name: str
    description: str
    followers_count: int
    following_count: int
    listed_count: int
    favourites_count: int
    statuses_count: int
    has_profile_image: bool
    has_banner_image: bool
    verified: bool
    posts: List["RawPost"] = field(default_factory=list)


@dataclass
class RawPost:
    created_at: datetime
    text: str
    retweet_count: int
    favorite_count: int
    is_retweet: bool
    has_url: bool
    has_hashtag: bool
    has_mention: bool
    in_reply_to: Optional[str] = None


@dataclass
class FeatureVector:
    """Final numeric vector fed into the model."""
    # --- metadata ---
    account_age_days: float
    followers_count: int
    following_count: int
    listed_count: int
    ff_ratio: float            # followers / (following + 1)
    statuses_count: int
    favourites_count: int
    has_profile_image: int     # 0/1
    has_banner_image: int
    bio_length: int
    is_verified: int
    name_digit_ratio: float    # digits in screen_name / len

    # --- activity ---
    posts_per_day: float
    retweet_ratio: float
    url_ratio: float
    hashtag_ratio: float
    mention_ratio: float
    reply_ratio: float

    # --- behavioral (timing) ---
    inter_arrival_mean: float  # avg seconds between posts
    inter_arrival_std: float   # low std → bot-like rhythm
    inter_arrival_cv: float    # coefficient of variation
    post_hour_entropy: float   # high entropy → posts all hours → suspicious
    night_post_ratio: float    # fraction posted 2–6 AM local

    # --- content ---
    avg_text_len: float
    unique_word_ratio: float   # lexical diversity
    avg_hashtags_per_post: float
    avg_urls_per_post: float
    duplicate_text_ratio: float  # copy-paste bots repeat content

    # label (None at inference time)
    label: Optional[int] = None   # 1 = bot, 0 = human


# ── Extractor ────────────────────────────────────────────────────────────────

class FeatureExtractor:
    """
    Usage:
        extractor = FeatureExtractor()
        fv = extractor.extract(profile)
        df_row = fv.to_series()
    """

    URL_RE = re.compile(r"https?://\S+")
    HASHTAG_RE = re.compile(r"#\w+")
    MENTION_RE = re.compile(r"@\w+")

    def extract(self, profile: RawProfile, label: Optional[int] = None) -> FeatureVector:
        now = datetime.now(timezone.utc)

        # Normalise timezone-naive datetimes
        created = profile.created_at
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)

        age_days = max((now - created).total_seconds() / 86_400, 1e-6)
        posts = profile.posts

        # ── metadata ──────────────────────────────────────
        ff_ratio = profile.followers_count / (profile.following_count + 1)
        bio_len  = len(profile.description or "")
        digits   = sum(c.isdigit() for c in profile.screen_name)
        name_digit_ratio = digits / max(len(profile.screen_name), 1)

        # ── activity ──────────────────────────────────────
        n = max(len(posts), 1)
        posts_per_day     = profile.statuses_count / age_days
        retweet_ratio     = sum(p.is_retweet   for p in posts) / n
        url_ratio         = sum(p.has_url       for p in posts) / n
        hashtag_ratio     = sum(p.has_hashtag   for p in posts) / n
        mention_ratio     = sum(p.has_mention   for p in posts) / n
        reply_ratio       = sum(p.in_reply_to is not None for p in posts) / n

        # ── behavioral (timing) ───────────────────────────
        (inter_mean, inter_std, inter_cv,
         hour_entropy, night_ratio) = self._timing_features(posts)

        # ── content ───────────────────────────────────────
        texts = [p.text for p in posts] if posts else []
        avg_text_len        = np.mean([len(t) for t in texts]) if texts else 0.0
        unique_word_ratio   = self._lexical_diversity(texts)
        avg_hashtags        = np.mean([len(self.HASHTAG_RE.findall(t)) for t in texts]) if texts else 0.0
        avg_urls            = np.mean([len(self.URL_RE.findall(t))     for t in texts]) if texts else 0.0
        duplicate_ratio     = self._duplicate_ratio(texts)

        return FeatureVector(
            account_age_days=age_days,
            followers_count=profile.followers_count,
            following_count=profile.following_count,
            listed_count=profile.listed_count,
            ff_ratio=ff_ratio,
            statuses_count=profile.statuses_count,
            favourites_count=profile.favourites_count,
            has_profile_image=int(profile.has_profile_image),
            has_banner_image=int(profile.has_banner_image),
            bio_length=bio_len,
            is_verified=int(profile.verified),
            name_digit_ratio=name_digit_ratio,
            posts_per_day=posts_per_day,
            retweet_ratio=retweet_ratio,
            url_ratio=url_ratio,
            hashtag_ratio=hashtag_ratio,
            mention_ratio=mention_ratio,
            reply_ratio=reply_ratio,
            inter_arrival_mean=inter_mean,
            inter_arrival_std=inter_std,
            inter_arrival_cv=inter_cv,
            post_hour_entropy=hour_entropy,
            night_post_ratio=night_ratio,
            avg_text_len=avg_text_len,
            unique_word_ratio=unique_word_ratio,
            avg_hashtags_per_post=avg_hashtags,
            avg_urls_per_post=avg_urls,
            duplicate_text_ratio=duplicate_ratio,
            label=label,
        )

    def extract_dataframe(self, profiles: List[RawProfile],
                          labels: Optional[List[int]] = None) -> pd.DataFrame:
        """Batch extract → DataFrame ready for model training."""
        lbl_iter = labels if labels else [None] * len(profiles)
        rows = [asdict(self.extract(p, l)) for p, l in zip(profiles, lbl_iter)]
        return pd.DataFrame(rows)

    # ── private helpers ───────────────────────────────────────────────────────

    def _timing_features(self, posts: List[RawPost]):
        if len(posts) < 2:
            return 0.0, 0.0, 0.0, 0.0, 0.0

        times = sorted(p.created_at for p in posts)
        gaps  = [(times[i+1] - times[i]).total_seconds()
                 for i in range(len(times)-1)]
        gaps  = [g for g in gaps if g >= 0]

        if not gaps:
            return 0.0, 0.0, 0.0, 0.0, 0.0

        mean = float(np.mean(gaps))
        std  = float(np.std(gaps))
        cv   = std / (mean + 1e-9)   # coefficient of variation

        # Hour-of-day entropy (24 buckets)
        hours = [t.hour for t in times]
        counts = np.bincount(hours, minlength=24).astype(float)
        counts /= counts.sum() + 1e-9
        entropy = -float(np.sum(counts * np.log(counts + 1e-9)))

        # Night posts (2–6 AM UTC)
        night = sum(2 <= h < 6 for h in hours) / len(hours)

        return mean, std, cv, entropy, night

    def _lexical_diversity(self, texts: List[str]) -> float:
        if not texts:
            return 0.0
        all_words  = " ".join(texts).lower().split()
        if not all_words:
            return 0.0
        return len(set(all_words)) / len(all_words)

    def _duplicate_ratio(self, texts: List[str]) -> float:
        if not texts:
            return 0.0
        normalized = [" ".join(t.lower().split()) for t in texts]
        dupes = len(normalized) - len(set(normalized))
        return dupes / len(normalized)


# ── Convenience: DataFrame → numpy ────────────────────────────────────────────

FEATURE_COLS = [f for f in FeatureVector.__dataclass_fields__ if f != "label"]


def df_to_xy(df: pd.DataFrame):
    """Split a feature DataFrame into X (numpy) and y (numpy) arrays."""
    X = df[FEATURE_COLS].values.astype(np.float32)
    y = df["label"].values.astype(np.int32) if "label" in df.columns else None
    return X, y
