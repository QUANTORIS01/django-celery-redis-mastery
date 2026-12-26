// ─── Utilities ─────────────────────────────────────────────
function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return decodeURIComponent(parts.pop().split(";").shift());
    return null;
}

async function postJSON(url) {
    const res = await fetch(url, {
        method: "POST",
        headers: { "X-CSRFToken": getCookie("csrftoken") },
    });
    return res.json();
}

async function fetchAd(placement, adType) {
    let url = `/api/ads/serve/${placement}/`;
    if (adType) url += `?ad_type=${encodeURIComponent(adType)}`;
    const res = await fetch(url);
    if (res.status === 429) return { error: "rate_limited" };
    return res.json();
}

async function trackClick(impressionId) {
    try { await postJSON(`/api/ads/click/${impressionId}/`); } catch (e) {}
}

// ─── Slot loader (banner/native/sidebar) ──────────────────
async function loadAdIntoSlot(placement, slotId) {
    const slot = document.getElementById(slotId);
    if (!slot) return;

    const data = await fetchAd(placement);
    if (data.error) {
        slot.innerHTML = `<div class="ad-placeholder">⚠️ Rate limited</div>`;
        return;
    }
    if (!data.ad) {
        slot.innerHTML = `<div class="ad-placeholder">No ad available</div>`;
        return;
    }
    const ad = data.ad;
    const isNative = ad.ad_type === "native";
    slot.innerHTML = `
        <div class="ad-card ${isNative ? "ad-card-native" : ""}">
            ${ad.media ? `<img src="${ad.media}" alt="${ad.title}" onerror="this.style.display='none'">` : ""}
            <div class="ad-card-body">
                <div class="ad-card-title">${ad.title}</div>
                <div class="ad-card-advertiser">by ${ad.advertiser}</div>
                <a href="${ad.target_url}" class="ad-card-cta"
                   onclick="trackClick(${data.impression_id})"
                   target="_blank">Learn more</a>
            </div>
        </div>
    `;
}

// ─── Video Player: pre-roll + mid-roll ────────────────────
const videoState = {
    preRollDone: false,
    midRollShown: false,
    adPlaying: false,
    handlingPlay: false,
    handlingMidRoll: false,
    midRollAt: 25,
};

function initVideoPlayer(midRollAt) {
    videoState.preRollDone = false;
    videoState.midRollShown = false;
    videoState.midRollAt = midRollAt;

    const mainVideo = document.getElementById("main-video");

    mainVideo.addEventListener("play", async function () {
        if (videoState.handlingPlay || videoState.adPlaying) return;
        if (videoState.preRollDone) return;

        videoState.handlingPlay = true;
        mainVideo.pause();

        await playVideoAdOverlay("pre_roll");

        videoState.preRollDone = true;
        videoState.handlingPlay = false;
        try { await mainVideo.play(); } catch (e) {}
    });

    mainVideo.addEventListener("timeupdate", async function () {
        if (videoState.handlingMidRoll || videoState.adPlaying) return;
        if (videoState.midRollShown) return;
        if (mainVideo.currentTime < videoState.midRollAt) return;

        videoState.handlingMidRoll = true;
        mainVideo.pause();

        await playVideoAdOverlay("mid_roll");

        videoState.midRollShown = true;
        videoState.handlingMidRoll = false;
        try { await mainVideo.play(); } catch (e) {}
    });
}

async function playVideoAdOverlay(adType) {
    videoState.adPlaying = true;

    const data = await fetchAd("video", adType);
    if (data.error || !data.ad || !data.ad.media) {
        console.warn("No video ad available for", adType);
        videoState.adPlaying = false;
        return;
    }

    const ad = data.ad;
    const overlay = document.getElementById("ad-overlay");
    const adVideo = document.getElementById("ad-video");
    const titleEl = document.getElementById("ad-title");
    const skipBtn = document.getElementById("ad-skip");
    const clickBtn = document.getElementById("ad-click");
    const timerEl = document.getElementById("ad-timer");

    titleEl.textContent = `${ad.title} — ${ad.advertiser}`;
    adVideo.src = ad.media;
    overlay.style.display = "flex";
    skipBtn.style.display = "none";
    timerEl.textContent = "";

    clickBtn.onclick = () => {
        trackClick(data.impression_id);
        window.open(ad.target_url, "_blank");
    };

    return new Promise((resolve) => {
        let elapsed = 0;
        let skipped = false;
        let ended = false;
        const skipAfter = ad.skip_after_seconds || 5;
        const duration = ad.duration_seconds || 15;

        const tick = setInterval(() => {
            elapsed++;
            const remaining = Math.max(0, duration - elapsed);
            timerEl.textContent = `Ad ends in ${remaining}s`;
            if (skipAfter > 0 && elapsed >= skipAfter) {
                skipBtn.style.display = "inline-block";
            }
            if (elapsed >= duration + 3) {
                if (!ended && !skipped) postJSON(`/api/ads/complete/${data.impression_id}/`);
                finish();
            }
        }, 1000);

        skipBtn.onclick = async () => {
            skipped = true;
            await postJSON(`/api/ads/skip/${data.impression_id}/`);
            finish();
        };

        adVideo.onended = async () => {
            ended = true;
            await postJSON(`/api/ads/complete/${data.impression_id}/`);
            finish();
        };

        function finish() {
            clearInterval(tick);
            try { adVideo.pause(); } catch (e) {}
            adVideo.src = "";
            overlay.style.display = "none";
            videoState.adPlaying = false;
            resolve();
        }

        // ⚠️ Do NOT call finish() on play failure - let the timer run
        adVideo.play().catch((e) => console.warn("ad video play failed:", e));
    });
}

// ─── Audio Player: mid-roll ad ────────────────────────────
const audioState = {
    midRollShown: false,
    adPlaying: false,
    handlingMidRoll: false,
    midRollAt: 20,
};

function initAudioPlayer(midRollAt) {
    audioState.midRollShown = false;
    audioState.adPlaying = false;
    audioState.midRollAt = midRollAt;

    const mainAudio = document.getElementById("main-audio");

    mainAudio.addEventListener("timeupdate", async function () {
        if (audioState.handlingMidRoll || audioState.adPlaying) return;
        if (audioState.midRollShown) return;
        if (mainAudio.currentTime < audioState.midRollAt) return;

        audioState.handlingMidRoll = true;

        mainAudio.pause();
        mainAudio.muted = true;
        console.log("⏸ Main audio paused. paused:", mainAudio.paused, "time:", mainAudio.currentTime.toFixed(2));

        await playAudioAdOverlay();

        audioState.midRollShown = true;
        audioState.handlingMidRoll = false;

        mainAudio.muted = false;
        try { await mainAudio.play(); } catch (e) {}
    });
}

async function playAudioAdOverlay() {
    audioState.adPlaying = true;

    const data = await fetchAd("audio");
    console.log("📢 Audio ad fetched:", data);

    if (data.error || !data.ad || !data.ad.media) {
        console.warn("❌ No audio ad available", data);
        audioState.adPlaying = false;
        return;
    }

    const ad = data.ad;
    const overlay = document.getElementById("audio-ad-overlay");
    const titleEl = document.getElementById("audio-ad-title");
    const advEl = document.getElementById("audio-ad-advertiser");
    const audioEl = document.getElementById("audio-ad-element");
    const clickBtn = document.getElementById("audio-ad-click");
    const timerEl = document.getElementById("audio-ad-timer");

    titleEl.textContent = ad.title;
    advEl.textContent = "by " + ad.advertiser;
    audioEl.src = ad.media;
    audioEl.muted = false;
    audioEl.load();
    overlay.style.display = "flex";
    timerEl.textContent = "";

    clickBtn.onclick = () => {
        trackClick(data.impression_id);
        window.open(ad.target_url, "_blank");
    };

    return new Promise((resolve) => {
        let elapsed = 0;
        let ended = false;
        const duration = ad.duration_seconds || 20;

        const tick = setInterval(() => {
            elapsed++;
            const remaining = Math.max(0, duration - elapsed);
            timerEl.textContent = `Audio ad ends in ${remaining}s`;
            if (elapsed >= duration + 5) {
                if (!ended) postJSON(`/api/ads/complete/${data.impression_id}/`);
                finish();
            }
        }, 1000);

        audioEl.onended = async () => {
            ended = true;
            await postJSON(`/api/ads/complete/${data.impression_id}/`);
            finish();
        };

        function finish() {
            clearInterval(tick);
            try { audioEl.pause(); } catch (e) {}
            audioEl.src = "";
            overlay.style.display = "none";
            audioState.adPlaying = false;
            resolve();
        }

        audioEl.play()
            .then(() => console.log("▶️ Audio ad STARTED playing:", ad.title, "url:", ad.media))
            .catch((e) => console.error("❌ Audio ad FAILED to play:", e));
    });
}

// ─── App Simulator: lock + premium ─────────────────────────
const SCREENS = {
    home: { title: "Home", items: ["Item 1", "Item 2", "Item 3"] },
    profile: { title: "Profile", items: ["Account", "Billing", "Sign out"] },
    settings: { title: "Settings", items: ["Notifications", "Theme", "Language"] },
};

function initAppPage(isPremium) {
    window._isPremium = isPremium;
}

function switchScreen(name) {
    const screen = SCREENS[name];
    if (!screen) return;
    document.getElementById("screen-title").textContent = screen.title;
    document.getElementById("screen-body").innerHTML = screen.items
        .map((i) => `<div class="app-item">${i}</div>`)
        .join("");
}

async function subscribePremium() {
    await postJSON("/api/ads/premium/subscribe/");
    window.location.reload();
}

async function cancelPremium() {
    await postJSON("/api/ads/premium/cancel/");
    window.location.reload();
}

async function watchAdAndUnlock() {
    document.getElementById("lock-modal").style.display = "none";
    await playInterstitialAd();
    document.getElementById("app-content").classList.remove("blurred");
}

async function playInterstitialAd() {
    const data = await fetchAd("app");
    if (data.error || !data.ad || !data.ad.media) {
        console.warn("No interstitial ad available", data);
        return;
    }

    const ad = data.ad;
    const overlay = document.getElementById("interstitial-overlay");
    const titleEl = document.getElementById("interstitial-title");
    const adVideo = document.getElementById("interstitial-video");
    const skipBtn = document.getElementById("interstitial-skip");
    const clickBtn = document.getElementById("interstitial-click");
    const timerEl = document.getElementById("interstitial-timer");

    titleEl.textContent = `${ad.title} — ${ad.advertiser}`;
    adVideo.src = ad.media;
    overlay.style.display = "flex";
    skipBtn.style.display = "none";
    timerEl.textContent = "";

    clickBtn.onclick = () => {
        trackClick(data.impression_id);
        window.open(ad.target_url, "_blank");
    };

    return new Promise((resolve) => {
        let elapsed = 0;
        let skipped = false;
        let ended = false;
        const skipAfter = ad.skip_after_seconds || 5;
        const duration = ad.duration_seconds || 10;

        const tick = setInterval(() => {
            elapsed++;
            const remaining = Math.max(0, duration - elapsed);
            timerEl.textContent = `Ad ends in ${remaining}s`;
            if (skipAfter > 0 && elapsed >= skipAfter) {
                skipBtn.style.display = "inline-block";
            }
            if (elapsed >= duration + 3) {
                if (!ended && !skipped) postJSON(`/api/ads/complete/${data.impression_id}/`);
                finish();
            }
        }, 1000);

        skipBtn.onclick = async () => {
            skipped = true;
            await postJSON(`/api/ads/skip/${data.impression_id}/`);
            finish();
        };

        adVideo.onended = async () => {
            ended = true;
            await postJSON(`/api/ads/complete/${data.impression_id}/`);
            finish();
        };

        function finish() {
            clearInterval(tick);
            try { adVideo.pause(); } catch (e) {}
            adVideo.src = "";
            overlay.style.display = "none";
            resolve();
        }

        // ⚠️ Do NOT call finish() on play failure - let the timer run
        adVideo.play().catch((e) => console.warn("interstitial play failed:", e));
    });
}
