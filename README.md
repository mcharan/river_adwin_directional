# ADWINChangeDetector — Directional ADWIN wrapper for River

A minimal wrapper around [`river.drift.ADWIN`](https://riverml.xyz/latest/api/drift/ADWIN/)
that replicates the **directional** behaviour of MOA's `ADWINChangeDetector.java`:
drift is only signalled when the error estimate **increased** relative to the
previous step.

## Motivation

`river.drift.ADWIN` fires `drift_detected` in both directions — when the error
rate rises *or* falls. In ensemble methods (e.g. ARF, ARTE, Online Bagging
variants) this causes a **reset cascade** after a concept change:

1. Concept change occurs → error rises → ADWIN fires → member is reset ✓
2. Freshly reset member starts learning → error falls quickly
3. ADWIN interprets the *fall* as another drift event → fires again → second reset ✗
4. Repeat → member never converges

MOA guards against this with a single check in
[`ADWINChangeDetector.java` (line 51)](https://github.com/Waikato/moa/blob/master/moa/src/main/java/moa/classifiers/core/driftdetection/ADWINChangeDetector.java):

```java
if (adwin.getEstimation() > ErrEstim)   // only fire if error got worse
```

This class reproduces that guard in Python.

### Observed impact

On the `sea_a` dataset (synthetic, abrupt drift):

| Detector | Drift events | Final accuracy |
|---|---|---|
| `river.drift.ADWIN` (bidirectional) | 35,344 | ~79% |
| `ADWINChangeDetector` (directional) | 300 | ~82% |

## Installation

No installation needed — copy `adwin_directional.py` into your project.

**Dependency**: `river >= 0.21`

```bash
pip install river
```

## Usage

```python
from adwin_directional import ADWINChangeDetector

detector = ADWINChangeDetector(delta=0.001)   # same default as MOA

for x, y in data_stream:
    y_pred = model.predict(x)
    error  = 0 if y_pred == y else 1

    detector.update(error)

    if detector.drift_detected:
        model.reset()          # only triggered when error genuinely increased

    model.learn(x, y)
```

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `delta` | float | `0.001` | ADWIN confidence — smaller = more sensitive |
| `**kwargs` | | | Forwarded to `river.drift.ADWIN` (e.g. `min_window_length`) |

### Properties

| Property | Type | Description |
|---|---|---|
| `drift_detected` | bool | `True` if drift signalled on the last `update()` call |
| `estimation` | float | Current error rate estimate maintained by ADWIN |

### Methods

| Method | Description |
|---|---|
| `update(value)` | Feed one observation (0 = correct, 1 = wrong) |
| `clone()` | Return a fresh detector with the same hyperparameters |

## Reference

Bifet, A., & Gavaldà, R. (2007).
*Learning from Time-Changing Data with Adaptive Windowing.*
SIAM International Conference on Data Mining (SDM 2007).
