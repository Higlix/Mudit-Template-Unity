---
summary: Optional mobile services: LevelPlay ads (banner, interstitial, rewarded), Firebase analytics and platform payments, each behind a root-scope toggle and an SDK define.
system: Monetization
paths:
  - Runtime/Services/AdsService/
  - Runtime/Services/AnalyticsServices.cs
  - Runtime/Services/PaymentServices.cs
  - Runtime/Interfaces/Services/IAdsService.cs
  - Runtime/Interfaces/Services/IAnalyticsService.cs
  - Runtime/Interfaces/Services/IPaymentService.cs
  - Runtime/Serializables/Configurations/IronSourceConfig.cs
related: [Boot]
---

# Monetization

These services are optional. A PC game like Unland Snow uses none of them.

| Service | Needs | Registered when |
|---|---|---|
| `AdsService` (LevelPlay) | `MUDIT_LEVELPLAY` define and the LevelPlay SDK | `isAdsEnabled` |
| `FirebaseAnalyticsService` | `MUDIT_FIREBASE` define and Firebase | `isAnalyticsEnabled` |
| Payments | nothing: `AndroidPaymentService` and `IOSPaymentService` on device, `MockPaymentService` in the Editor and elsewhere | `isPaymentsEnabled` |

`AdsService` drives three controllers. Each loads, shows, and reloads after a show or a failure.
- `BannerController`: show, and toggle visibility.
- `InterstitialController`.
- `RewardedController`: `ShowRewarded(onReward)` calls `onReward` only when the ad was watched.

## Files

| File | What it does |
|---|---|
| `Runtime/Services/AdsService/AdsService.cs` | LevelPlay init from `IronSourceConfig`, and the three ad controllers. |
| `Runtime/Services/AdsService/AdControllers/BannerController.cs` | Banner load and visibility. |
| `Runtime/Services/AdsService/AdControllers/InterstitialController.cs` | Interstitial load and show. |
| `Runtime/Services/AdsService/AdControllers/RewardedController.cs` | Rewarded load, show with a reward callback, readiness. |
| `Runtime/Services/AnalyticsServices.cs` | `FirebaseAnalyticsService`: Firebase init and event logging. |
| `Runtime/Services/PaymentServices.cs` | Android, iOS and mock payment services (init only for now). |
| `Runtime/Interfaces/Services/IAdsService.cs` | The ads interface. |
| `Runtime/Interfaces/Services/IAnalyticsService.cs` | The analytics interface. |
| `Runtime/Interfaces/Services/IPaymentService.cs` | The payments interface. |
| `Runtime/Serializables/Configurations/IronSourceConfig.cs` | LevelPlay app keys and ad unit IDs per platform (in `ServiceData`). |

## Gotchas

- **Keep these toggles off in games that don't use them.** On, but without the SDK define, the root scope logs a warning and skips the service.
- **Payments are init-only stubs:** they log their initialization and do nothing else yet.
- `IAnalyticsService.LogAddNewtork` is misspelled ("Newtork"). Renaming it would break callers.
