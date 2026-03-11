"""
src/features/synthetic_data.py
-------------------------------
Generates realistic synthetic profiles for prototyping & testing
when a real labeled dataset is not yet available.

BOT archetypes:
  - Spammer       : high url_ratio, posts rapidly, near-zero bio
  - Amplifier     : near-100% retweet_ratio, followers ≈ 0
  - Sleeper       : created long ago, dormant, sudden burst
  - LLM-mimicker  : human-like text but rhythmic posting cadence

HUMAN archetypes:
  - Casual        : irregular posting, mixed content
  - Power user    : high engagement, low ff_ratio
  - Lurker        : mostly favourites, rarely posts
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from typing import List, Tuple

import numpy as np

try:
    from features.extractor import RawProfile, RawPost
except ImportError:
    from .extractor import RawProfile, RawPost


rng = np.random.default_rng(42)


# ── helpers ───────────────────────────────────────────────────────────────────

def _rand_dt(days_ago_min: float, days_ago_max: float) -> datetime:
    delta = rng.uniform(days_ago_min * 86_400, days_ago_max * 86_400)
    return datetime.now(timezone.utc) - timedelta(seconds=delta)


def _make_posts(n: int,
                start: datetime,
                inter_mean: float,
                inter_std: float,
                url_prob: float,
                hashtag_prob: float,
                retweet_prob: float,
                texts: List[str]) -> List[RawPost]:
    posts = []
    t = start
    for _ in range(n):
        gap = max(rng.normal(inter_mean, inter_std), 1)
        t = t + timedelta(seconds=gap)
        if t > datetime.now(timezone.utc):
            break
        text = random.choice(texts)
        posts.append(RawPost(
            created_at=t,
            text=text,
            retweet_count=int(rng.poisson(2)),
            favorite_count=int(rng.poisson(5)),
            is_retweet=rng.random() < retweet_prob,
            has_url=rng.random() < url_prob,
            has_hashtag=rng.random() < hashtag_prob,
            has_mention=rng.random() < 0.3,
            in_reply_to=None,
        ))
    return posts


# ── bot generators ────────────────────────────────────────────────────────────

def _make_spammer_bot() -> RawProfile:
    created = _rand_dt(1, 60)
    n_posts = int(rng.uniform(200, 2000))
    spam_texts = [
        f"Click here to win! https://scam{rng.integers(1000)}.xyz #crypto #free",
        f"Earn $500/day from home! https://spam{rng.integers(1000)}.net #money",
        "🚀 BITCOIN GIVEAWAY! Send 0.1 BTC get 1 BTC back! Limited time!",
    ]
    posts = _make_posts(
        n=min(n_posts, 200),
        start=created,
        inter_mean=120,       # every 2 minutes — very fast
        inter_std=15,         # very rhythmic
        url_prob=0.95,
        hashtag_prob=0.9,
        retweet_prob=0.1,
        texts=spam_texts,
    )
    return RawProfile(
        user_id=f"bot_{rng.integers(1e9)}",
        created_at=created,
        screen_name=f"user{rng.integers(9999)}bot{rng.integers(99)}",
        description="",
        followers_count=int(rng.uniform(0, 30)),
        following_count=int(rng.uniform(3000, 8000)),
        listed_count=0,
        favourites_count=int(rng.uniform(0, 10)),
        statuses_count=n_posts,
        has_profile_image=rng.random() < 0.2,
        has_banner_image=False,
        verified=False,
        posts=posts,
    )


def _make_amplifier_bot() -> RawProfile:
    created = _rand_dt(30, 365)
    n_posts = int(rng.uniform(500, 5000))
    rt_texts = ["RT @user: some political message", "RT @news: breaking story"]
    posts = _make_posts(
        n=min(n_posts, 200),
        start=created,
        inter_mean=300,
        inter_std=30,
        url_prob=0.4,
        hashtag_prob=0.7,
        retweet_prob=0.97,      # almost always retweets
        texts=rt_texts,
    )
    return RawProfile(
        user_id=f"bot_{rng.integers(1e9)}",
        created_at=created,
        screen_name=f"realuser{rng.integers(9999)}",
        description="Sharing the truth. #MAGA #news",
        followers_count=int(rng.uniform(0, 50)),
        following_count=int(rng.uniform(4000, 9000)),
        listed_count=0,
        favourites_count=int(rng.uniform(0, 100)),
        statuses_count=n_posts,
        has_profile_image=rng.random() < 0.5,
        has_banner_image=False,
        verified=False,
        posts=posts,
    )


def _make_llm_bot() -> RawProfile:
    """Sophisticated bot that writes human-like text but has rhythmic timing."""
    created = _rand_dt(90, 730)
    n_posts = int(rng.uniform(100, 800))
    llm_texts = [
        "Just had an amazing coffee this morning. Life is good ☕",
        "Can't believe how fast this year is going. Stay positive everyone!",
        "Working from home has its perks. #productivity",
        "Great game last night! What a finish. #sports",
        "Just finished reading a great book. Highly recommend it.",
    ]
    posts = _make_posts(
        n=min(n_posts, 200),
        start=created,
        inter_mean=3600,        # every hour — rhythmic but plausible
        inter_std=120,          # suspiciously low variance for hourly
        url_prob=0.1,
        hashtag_prob=0.3,
        retweet_prob=0.2,
        texts=llm_texts,
    )
    return RawProfile(
        user_id=f"bot_{rng.integers(1e9)}",
        created_at=created,
        screen_name=f"{''.join(random.choices('abcdefghijklmnop', k=8))}",
        description="Coffee lover. Dog parent. Tech enthusiast.",
        followers_count=int(rng.uniform(50, 300)),
        following_count=int(rng.uniform(200, 600)),
        listed_count=int(rng.uniform(0, 5)),
        favourites_count=int(rng.uniform(100, 500)),
        statuses_count=n_posts,
        has_profile_image=True,
        has_banner_image=rng.random() < 0.4,
        verified=False,
        posts=posts,
    )


# ── human generators ──────────────────────────────────────────────────────────

def _make_casual_human() -> RawProfile:
    created = _rand_dt(180, 3650)
    n_posts = int(rng.uniform(50, 2000))
    human_texts = [
        "Had a great weekend with family 😊",
        "This traffic is killing me. Why does this city have no infrastructure?",
        "Just watched the new season. No spoilers but WOW.",
        "Coffee > everything else.",
        "Random thought: why do we say 'heads up' when we should duck?",
        f"Check this out: https://legit-article.com/story{rng.integers(100)}",
        "#ThrowbackThursday to better times #tbt",
    ]
    posts = _make_posts(
        n=min(n_posts, 200),
        start=created,
        inter_mean=rng.uniform(3_600, 86_400),   # 1h–24h between posts
        inter_std=rng.uniform(1_000, 30_000),     # high variance
        url_prob=rng.uniform(0.05, 0.3),
        hashtag_prob=rng.uniform(0.05, 0.4),
        retweet_prob=rng.uniform(0.1, 0.5),
        texts=human_texts,
    )
    return RawProfile(
        user_id=f"human_{rng.integers(1e9)}",
        created_at=created,
        screen_name=f"{''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=rng.integers(5,12)))}",
        description=random.choice([
            "Just a person on the internet.",
            "Mom | Teacher | Coffee Addict",
            "Sports fan. Occasional ranter.",
            "",
        ]),
        followers_count=int(rng.lognormal(5, 1.5)),
        following_count=int(rng.lognormal(5, 1.2)),
        listed_count=int(rng.uniform(0, 20)),
        favourites_count=int(rng.lognormal(7, 1.5)),
        statuses_count=n_posts,
        has_profile_image=rng.random() < 0.85,
        has_banner_image=rng.random() < 0.5,
        verified=False,
        posts=posts,
    )


def _make_power_user() -> RawProfile:
    created = _rand_dt(365, 5000)
    n_posts = int(rng.uniform(5000, 50000))
    texts = [
        "Thread 🧵: Here's everything wrong with the current approach to AI safety...",
        "Replying to @someone — great point, but I think you're missing the nuance here.",
        "New blog post: The future of distributed systems. Link in bio.",
        "This paper from @lab is genuinely groundbreaking. A must-read.",
    ]
    posts = _make_posts(
        n=min(n_posts, 200),
        start=created,
        inter_mean=rng.uniform(600, 7200),
        inter_std=rng.uniform(500, 5000),
        url_prob=0.5,
        hashtag_prob=0.2,
        retweet_prob=0.3,
        texts=texts,
    )
    return RawProfile(
        user_id=f"human_{rng.integers(1e9)}",
        created_at=created,
        screen_name=f"{''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=rng.integers(6,14)))}",
        description="Engineer @ BigCo. Opinions my own. Building things.",
        followers_count=int(rng.lognormal(8, 1)),
        following_count=int(rng.lognormal(6, 0.8)),
        listed_count=int(rng.uniform(10, 200)),
        favourites_count=int(rng.lognormal(9, 1)),
        statuses_count=n_posts,
        has_profile_image=True,
        has_banner_image=True,
        verified=rng.random() < 0.1,
        posts=posts,
    )


# ── public API ────────────────────────────────────────────────────────────────

BOT_FACTORIES = [_make_spammer_bot, _make_amplifier_bot, _make_llm_bot]
HUMAN_FACTORIES = [_make_casual_human, _make_power_user]


def generate_dataset(n_bots: int = 500,
                     n_humans: int = 500) -> Tuple[List[RawProfile], List[int]]:
    """
    Returns (profiles, labels) where label 1 = bot, 0 = human.
    """
    profiles, labels = [], []

    for _ in range(n_bots):
        factory = random.choice(BOT_FACTORIES)
        profiles.append(factory())
        labels.append(1)

    for _ in range(n_humans):
        factory = random.choice(HUMAN_FACTORIES)
        profiles.append(factory())
        labels.append(0)

    # Shuffle
    combined = list(zip(profiles, labels))
    random.shuffle(combined)
    profiles, labels = zip(*combined)
    return list(profiles), list(labels)
