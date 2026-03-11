// ── Test Examples ────────────────────────────────────────────────────────────

const EXAMPLES = {
    spammer: {
        account_age_days: 15,
        followers_count: 12,
        following_count: 4800,
        listed_count: 0,
        statuses_count: 9500,
        favourites_count: 3,
        has_profile_image: 0,
        has_banner_image: 0,
        bio_length: 0,
        is_verified: 0,
        name_digit_ratio: 0.6,
        posts_per_day: 633,
        retweet_ratio: 0.05,
        url_ratio: 0.92,
        hashtag_ratio: 0.85,
        mention_ratio: 0.1,
        reply_ratio: 0.01,
        inter_arrival_mean: 60,
        inter_arrival_std: 8,
        inter_arrival_cv: 0.13,
        post_hour_entropy: 3.1,
        night_post_ratio: 0.25,
        avg_text_len: 45,
        unique_word_ratio: 0.15,
        avg_hashtags_per_post: 5.2,
        avg_urls_per_post: 1.8,
        duplicate_text_ratio: 0.82,
    },
    amplifier: {
        account_age_days: 45,
        followers_count: 35,
        following_count: 6200,
        listed_count: 0,
        statuses_count: 15000,
        favourites_count: 10,
        has_profile_image: 1,
        has_banner_image: 0,
        bio_length: 12,
        is_verified: 0,
        name_digit_ratio: 0.45,
        posts_per_day: 333,
        retweet_ratio: 0.97,
        url_ratio: 0.02,
        hashtag_ratio: 0.05,
        mention_ratio: 0.88,
        reply_ratio: 0.01,
        inter_arrival_mean: 120,
        inter_arrival_std: 15,
        inter_arrival_cv: 0.12,
        post_hour_entropy: 3.15,
        night_post_ratio: 0.22,
        avg_text_len: 30,
        unique_word_ratio: 0.2,
        avg_hashtags_per_post: 0.5,
        avg_urls_per_post: 0.1,
        duplicate_text_ratio: 0.45,
    },
    llm: {
        account_age_days: 90,
        followers_count: 250,
        following_count: 180,
        listed_count: 3,
        statuses_count: 5000,
        favourites_count: 200,
        has_profile_image: 1,
        has_banner_image: 1,
        bio_length: 100,
        is_verified: 0,
        name_digit_ratio: 0.1,
        posts_per_day: 55,
        retweet_ratio: 0.1,
        url_ratio: 0.3,
        hashtag_ratio: 0.4,
        mention_ratio: 0.2,
        reply_ratio: 0.05,
        inter_arrival_mean: 900,
        inter_arrival_std: 50,
        inter_arrival_cv: 0.055,
        post_hour_entropy: 3.1,
        night_post_ratio: 0.18,
        avg_text_len: 200,
        unique_word_ratio: 0.55,
        avg_hashtags_per_post: 2.0,
        avg_urls_per_post: 0.8,
        duplicate_text_ratio: 0.12,
    },
    casual: {
        account_age_days: 1800,
        followers_count: 420,
        following_count: 380,
        listed_count: 8,
        statuses_count: 3200,
        favourites_count: 5500,
        has_profile_image: 1,
        has_banner_image: 1,
        bio_length: 95,
        is_verified: 0,
        name_digit_ratio: 0.0,
        posts_per_day: 1.8,
        retweet_ratio: 0.35,
        url_ratio: 0.1,
        hashtag_ratio: 0.15,
        mention_ratio: 0.4,
        reply_ratio: 0.45,
        inter_arrival_mean: 14400,
        inter_arrival_std: 18000,
        inter_arrival_cv: 1.25,
        post_hour_entropy: 2.0,
        night_post_ratio: 0.02,
        avg_text_len: 110,
        unique_word_ratio: 0.78,
        avg_hashtags_per_post: 0.5,
        avg_urls_per_post: 0.15,
        duplicate_text_ratio: 0.03,
    },
    power: {
        account_age_days: 3500,
        followers_count: 45000,
        following_count: 800,
        listed_count: 350,
        statuses_count: 28000,
        favourites_count: 18000,
        has_profile_image: 1,
        has_banner_image: 1,
        bio_length: 140,
        is_verified: 1,
        name_digit_ratio: 0.0,
        posts_per_day: 8,
        retweet_ratio: 0.2,
        url_ratio: 0.25,
        hashtag_ratio: 0.3,
        mention_ratio: 0.35,
        reply_ratio: 0.4,
        inter_arrival_mean: 5400,
        inter_arrival_std: 7200,
        inter_arrival_cv: 1.33,
        post_hour_entropy: 1.8,
        night_post_ratio: 0.01,
        avg_text_len: 150,
        unique_word_ratio: 0.82,
        avg_hashtags_per_post: 1.2,
        avg_urls_per_post: 0.4,
        duplicate_text_ratio: 0.02,
    },
};

// Feature column order (must match FEATURE_COLS in extractor.py)
const FEATURE_COLS = [
    "account_age_days", "followers_count", "following_count", "listed_count",
    "ff_ratio", "statuses_count", "favourites_count", "has_profile_image",
    "has_banner_image", "bio_length", "is_verified", "name_digit_ratio",
    "posts_per_day", "retweet_ratio", "url_ratio", "hashtag_ratio",
    "mention_ratio", "reply_ratio", "inter_arrival_mean", "inter_arrival_std",
    "inter_arrival_cv", "post_hour_entropy", "night_post_ratio", "avg_text_len",
    "unique_word_ratio", "avg_hashtags_per_post", "avg_urls_per_post",
    "duplicate_text_ratio",
];

// Fields that are checkboxes
const CHECKBOX_FIELDS = ["has_profile_image", "has_banner_image", "is_verified"];

// ── Load Example ────────────────────────────────────────────────────────────

function loadExample(name) {
    const ex = EXAMPLES[name];
    if (!ex) return;

    for (const [key, val] of Object.entries(ex)) {
        const el = document.getElementById(key);
        if (!el) continue;

        if (CHECKBOX_FIELDS.includes(key)) {
            el.checked = !!val;
        } else {
            el.value = val;
        }
    }

    // Flash the example card
    document.querySelectorAll('.example-card').forEach(c => c.style.transform = '');
    event.currentTarget.style.transform = 'translateY(-3px) scale(1.02)';
    setTimeout(() => { event.currentTarget.style.transform = ''; }, 300);

    // Auto-analyze
    analyze();
}

// ── Gather Form Data ────────────────────────────────────────────────────────

function gatherFeatures() {
    const features = {};

    for (const col of FEATURE_COLS) {
        if (col === "ff_ratio") {
            // Computed from followers/following
            const followers = parseFloat(document.getElementById("followers_count")?.value || 0);
            const following = parseFloat(document.getElementById("following_count")?.value || 0);
            features.ff_ratio = followers / (following + 1);
        } else if (CHECKBOX_FIELDS.includes(col)) {
            features[col] = document.getElementById(col)?.checked ? 1 : 0;
        } else {
            features[col] = parseFloat(document.getElementById(col)?.value || 0);
        }
    }

    return features;
}

// ── Analyze ─────────────────────────────────────────────────────────────────

async function analyze() {
    const btn = document.getElementById("analyzeBtn");
    btn.classList.add("loading");
    btn.querySelector("span:last-child").textContent = "Analyzing...";

    const features = gatherFeatures();

    try {
        const res = await fetch("/api/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ features }),
        });

        const data = await res.json();

        if (data.success) {
            showResult(data, features);
        } else {
            alert("Error: " + (data.error || "Unknown error"));
        }
    } catch (err) {
        alert("Connection error. Is the server running?\n\n" + err.message);
    } finally {
        btn.classList.remove("loading");
        btn.querySelector("span:last-child").textContent = "Analyze Profile";
    }
}

// ── Show Result ─────────────────────────────────────────────────────────────

function showResult(data, features) {
    const placeholder = document.getElementById("resultPlaceholder");
    const content = document.getElementById("resultContent");
    const verdictHeader = document.getElementById("verdictHeader");
    const verdictIcon = document.getElementById("verdictIcon");
    const verdictLabel = document.getElementById("verdictLabel");
    const verdictSub = document.getElementById("verdictSub");
    const gaugeFill = document.getElementById("gaugeFill");
    const gaugeValue = document.getElementById("gaugeValue");
    const riskBadge = document.getElementById("riskBadge");
    const riskText = document.getElementById("riskText");
    const breakdownGrid = document.getElementById("breakdownGrid");

    placeholder.classList.add("hidden");
    content.classList.remove("hidden");

    const prob = data.bot_probability;
    const verdict = data.verdict;

    // Verdict header
    verdictHeader.className = "verdict-header";
    verdictLabel.className = "";
    if (verdict === "BOT") {
        verdictHeader.classList.add("bot-verdict");
        verdictIcon.textContent = "🤖";
        verdictLabel.textContent = "BOT DETECTED";
        verdictLabel.classList.add("verdict-bot");
        verdictSub.textContent = `${(prob * 100).toFixed(1)}% bot probability`;
    } else if (verdict === "SUSPICIOUS") {
        verdictHeader.classList.add("suspicious-verdict");
        verdictIcon.textContent = "⚠️";
        verdictLabel.textContent = "SUSPICIOUS";
        verdictLabel.classList.add("verdict-suspicious");
        verdictSub.textContent = `${(prob * 100).toFixed(1)}% bot probability`;
    } else {
        verdictHeader.classList.add("human-verdict");
        verdictIcon.textContent = "✅";
        verdictLabel.textContent = "HUMAN";
        verdictLabel.classList.add("verdict-human");
        verdictSub.textContent = `Only ${(prob * 100).toFixed(1)}% bot probability`;
    }

    // Gauge
    gaugeFill.className = "gauge-fill";
    if (prob >= 0.75) gaugeFill.classList.add("high");
    else if (prob >= 0.45) gaugeFill.classList.add("medium");
    else gaugeFill.classList.add("low");

    // Animate gauge
    setTimeout(() => {
        gaugeFill.style.width = `${prob * 100}%`;
    }, 100);

    // Animate number
    animateValue(gaugeValue, 0, prob * 100, 800);

    // Risk badge
    riskBadge.className = "risk-badge";
    const risk = data.risk_tier.toLowerCase();
    riskBadge.classList.add(risk);
    riskText.textContent = `${data.risk_tier} RISK`;

    // Feature breakdown — show the most interesting features
    const interestingFeatures = [
        { key: "posts_per_day", label: "Posts/Day" },
        { key: "followers_count", label: "Followers" },
        { key: "ff_ratio", label: "FF Ratio" },
        { key: "retweet_ratio", label: "RT Ratio" },
        { key: "duplicate_text_ratio", label: "Duplicate %" },
        { key: "inter_arrival_cv", label: "Timing CV" },
        { key: "unique_word_ratio", label: "Vocab Diversity" },
        { key: "night_post_ratio", label: "Night Posts" },
        { key: "name_digit_ratio", label: "Name Digits" },
        { key: "account_age_days", label: "Age (days)" },
    ];

    breakdownGrid.innerHTML = interestingFeatures
        .map(({ key, label }) => {
            const val = features[key] ?? 0;
            const display = Number.isInteger(val) ? val : val.toFixed(3);
            return `
        <div class="breakdown-item">
          <span class="feat-name">${label}</span>
          <span class="feat-val">${display}</span>
        </div>
      `;
        })
        .join("");
}

// ── Animate Number ──────────────────────────────────────────────────────────

function animateValue(el, start, end, duration) {
    const startTime = performance.now();
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
        const current = start + (end - start) * eased;
        el.textContent = `${current.toFixed(1)}%`;
        if (progress < 1) requestAnimationFrame(update);
    }
    requestAnimationFrame(update);
}
