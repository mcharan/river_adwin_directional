from river import drift


class ADWINChangeDetector:
    """
    Wrapper over river.drift.ADWIN that replicates the directional behaviour of
    ADWINChangeDetector.java from MOA: drift is only signalled when the error
    estimate **increased** relative to the previous step.

    Background
    ----------
    river.drift.ADWIN fires drift_detected in both directions — when error rises
    *or* falls.  In ensemble methods this causes a reset cascade after concept
    change: the freshly reset learner improves rapidly, ADWIN interprets the
    improvement as drift, triggers another reset, and accuracy spirals downward.

    MOA avoids this with a single guard (ADWINChangeDetector.java, line 51):

        if (adwin.getEstimation() > ErrEstim)   // only fire if error got worse

    This class reproduces that guard.

    Parameters
    ----------
    delta : float
        ADWIN confidence parameter (default 1e-3, same as MOA).
    **kwargs
        Additional keyword arguments forwarded to river.drift.ADWIN
        (e.g. min_window_length).

    Usage
    -----
    >>> detector = ADWINChangeDetector(delta=0.001)
    >>> for error_signal in stream:          # 0 = correct, 1 = wrong
    ...     detector.update(error_signal)
    ...     if detector.drift_detected:
    ...         reset_your_model()

    Requirements
    ------------
    river >= 0.21  (pip install river)
    """

    def __init__(self, delta: float = 0.001, **kwargs):
        self._adwin = drift.ADWIN(delta=delta, **kwargs)
        self._drift_detected = False

    def update(self, value: float) -> None:
        prev_estimation = self._adwin.estimation
        self._adwin.update(value)
        self._drift_detected = (
            self._adwin.drift_detected
            and self._adwin.estimation > prev_estimation
        )

    @property
    def drift_detected(self) -> bool:
        return self._drift_detected

    @property
    def estimation(self) -> float:
        """Current error rate estimate maintained by ADWIN."""
        return self._adwin.estimation

    def clone(self) -> "ADWINChangeDetector":
        """Return a fresh detector with the same hyperparameters."""
        return ADWINChangeDetector(
            delta=self._adwin.delta,
            min_window_length=self._adwin.min_window_length,
        )
