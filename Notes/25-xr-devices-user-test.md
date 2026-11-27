# 25. XR devices for the user test, and splitting the computation

Research of 2026-11-27 (web; nothing installed). The author asked which XR devices could carry the user test after
K1, K2 and Fusion, and how the computation could be split between the device and a computer to lower the delay.
Marks: **[U]** = not verified in a source. Device facts change fast; recheck before buying.

## Options

| Device | Live camera frames for my own app | Hints | Where my code runs | Battery | Price / Europe | Notes |
|---|---|---|---|---|---|---|
| Ray-Ban Meta Gen 2 (owned) | yes, via Meta's Wearables Device Access Toolkit (DAT) into a phone app: 720×1280, 504×896 or 360×640 at 2 to 30 fps over Bluetooth; under low bandwidth it lowers resolution first, then frame rate (never below 15 fps); the mic comes with it | voice only (glasses speakers) | phone | up to 8 h | about €419 | light; may fog over a pot |
| Meta Ray-Ban Display + Neural Band | same DAT camera path | small display (DAT display UI or web apps), wristband gestures; up to 100 testers per release channel | phone / web app | about 6 h | €899; sold in IT/FR/DE since Oct 2026; Portugal [U] | best fit for glanceable hints |
| Snap Spectacles (2024 dev kit) | Camera Module (experimental) inside Lens Studio | AR display, 46° | on the glasses | about 45 min | €110 / month, 12-month commitment | battery too short |
| Meta Quest 3 / 3S | Passthrough Camera API, 1280×960 (1280×1280 from Horizon OS v83), 20 to 40 ms capture latency | full mixed reality | on the headset | about 2 h [U] | €360 (3S) / €620 (3) | a closed headset near a stove and a knife needs a safety protocol |
| Apple Vision Pro | main camera only through an enterprise entitlement | full | on device | about 2 h [U] | about €4,000 [U] | approval barrier |
| Samsung Galaxy XR | world camera through Android camera permission | full | on device | [U] | $1,799; Portugal not confirmed | heavy |
| Xreal Aura, Rokid, Android XR glasses | camera access unconfirmed or developer-preview only | display | – | – | – | not ready |
| Even Realities G2 | no camera | display | phone | – | $599 | display-only companion |
| Brilliant Labs Halo | open source; camera about 15 fps (community report) | colour display | small MCU | 14 h (claimed) | $299 | cheap, low image quality |
| Vuzix M400 | Android, 4K30 camera | monocular display | on device | – | $1,799 | enterprise |
| Project Aria Gen 2 | research kit, application only | no display | custom chip | – | free to approved labs | recording, not hints |
| HoloLens 2 | discontinued (updates end 31 Dec 2027) | – | – | – | – | avoid |

## Splitting the computation

- On the Meta glasses no third-party code runs on the glasses; frames arrive in the phone app.
- The cheap "has something changed?" gate (DINOv2-small, 17 ms per frame on a laptop CPU, E19) could run on the phone
  and forward only useful frames over Wi-Fi to the MacBook or the RTX 5090 that runs the observer. That saves
  bandwidth and model calls. Running DINOv2 on a phone (Core ML / NNAPI) is plausible [U].
- Meta notes that compression lowers effective image quality; a lower resolution or frame rate can look better.
- No published glasses-to-phone latency for DAT was found [U]. DAT 1.0 listed frame freezes in its changelog.
- Published local splits:
  - OpenGlass (arXiv:2607.03213): ESP32 glasses over Wi-Fi to a local multimodal model on a laptop GPU; median
    1,000 ms from user to audio with resized frames, 1,600 ms with raw 720p.
  - Edge episodic-memory QA with Qwen3-VL on an 8 GB GPU (arXiv:2602.22455): 51.8 % vs 56.0 % for the cloud.
- Ways to make the assistant feel faster:
  - a short sound or "checking…" glyph the moment the gate fires;
  - Fusion prepares the likely next hint from K1, so it only has to confirm it;
  - stream the hint's speech as it is generated;
  - ask the glasses for 504×896 at 7 fps rather than the maximum;
  - run the observer on the 5090 so each look takes well under the MacBook's 3.5 s.

## Recommendation

1. **Meta Ray-Ban Display with the Neural Band (DAT).** Same camera path and form factor as the author's recordings; the
   only light glasses with an official live-camera API and an official display API. Frames stay in the author's
   phone app and go to a local laptop or the 5090 (whether Meta's servers are fully bypassed is our reading of the
   docs [U]). Risks: availability in Portugal (Spain or France otherwise), the 100-tester limit, stream stability.
2. **Fallback at no cost: the owned Ray-Ban Meta** with DAT camera access and spoken hints.
3. **If a screen is required on a budget: Quest 3S** with the Passthrough Camera API, with a safety protocol for the stove.

**Author (2026-11-27):** will ask the professors which devices the lab can lend before choosing; nothing bought.

## Sources

Meta DAT overview https://wearables.developer.meta.com/docs/build-overview/ ; DAT streaming resolution
https://wearables.developer.meta.com/docs/reference/ios_swift/dat/0.6/mwdatcamera_streamingresolution ; DAT audio
https://wearables.developer.meta.com/docs/develop/dat/microphones-and-speakers/ ; display glasses
https://developers.meta.com/blog/build-for-display-glasses/ ; Display in Europe
https://pasqualepillitteri.it/en/news/18058/meta-ray-ban-display-launches-italy-france-germany-899-euro ; Ray-Ban Meta
Gen 2 https://www.meta.com/blog/ray-ban-meta-gen-2-now-available-ai-glasses-extended-battery-life-3k-video/ ; Spectacles
https://spectacles.com/lens-studio , https://www.uploadvr.com/snap-spectacles-5-ar/ ; Quest passthrough camera
https://developers.meta.com/horizon/documentation/unity/unity-pca-overview/ ; passthrough latency
https://mixed-news.com/en/quest-3-vision-pro-passthrough-latency-measurement/ ; Vision Pro main camera
https://developer.apple.com/documentation/visionos/accessing-the-main-camera ; Android XR camera
https://roadtovr.com/google-android-xr-passthrough-camera-access/ ; Even Realities
https://hub.evenrealities.com/docs/get-started/overview ; Brilliant Labs https://www.brilliant.xyz/products/halo ; Vuzix
https://www.vuzix.com/pages/compare-smart-glasses ; Aria Gen 2 https://www.meta.com/blog/aria-gen-2-updates/ ; HoloLens 2
https://roadtovr.com/microsoft-hololens-2-discontinued-support-2027-hololens-3/ ; DAT 1.0.1 issues
https://mixed-news.com/en/meta-wearables-device-access-toolkit-1-0-1-hevc-buffer-corruption/ ; OpenGlass
https://arxiv.org/abs/2607.03213 ; edge memory QA https://arxiv.org/abs/2602.22455
