from typing import List, Sequence, Tuple

def ema(series: Sequence[float], period: int) -> List[float]:
    k = 2 / (period + 1)
    out: List[float] = []
    ema_val: float | None = None
    for v in series:
        ema_val = float(v) if ema_val is None else float(v) * k + ema_val * (1 - k)
        out.append(ema_val)
    return out

def atr(highs: Sequence[float], lows: Sequence[float], closes: Sequence[float], period: int = 14) -> List[float]:
    """Simple ATR implementation (Wilder's smoothing)."""
    n = min(len(highs), len(lows), len(closes))
    if n == 0:
        return []
    trs: List[float] = []
    prev_close = float(closes[0])
    for i in range(n):
        h = float(highs[i])
        l = float(lows[i])
        tr = max(h - l, abs(h - prev_close), abs(l - prev_close))
        trs.append(tr)
        prev_close = float(closes[i])
    out: List[float] = []
    atr_val: float | None = None
    for i, tr in enumerate(trs):
        if i == period - 1 and atr_val is None:
            atr_val = sum(trs[:period]) / period
        elif i >= period:
            atr_val = ((atr_val * (period - 1)) + tr) / period  # Wilder's smoothing
        if atr_val is None:
            out.append(tr)  # warm-up
        else:
            out.append(atr_val)
    return out

def psar(high_low: Sequence[Tuple[float, float]], step: float = 0.02, max_step: float = 0.2) -> List[float]:
    """Parabolic SAR (simplified). Input: list of (high, low). Returns list of SAR values."""
    n = len(high_low)
    if n == 0:
        return []
    highs = [float(h) for h, _ in high_low]
    lows = [float(l) for _, l in high_low]
    # Initialize trend based on first two candles
    uptrend = True
    if n > 1:
        uptrend = highs[1] >= highs[0]
    af = step
    ep = highs[0] if uptrend else lows[0]
    sar = lows[0] if uptrend else highs[0]
    out: List[float] = [sar]
    for i in range(1, n):
        prev_sar = sar
        # Update SAR
        sar = prev_sar + af * (ep - prev_sar)
        # Ensure SAR is within previous two periods' range
        if uptrend:
            sar = min(sar, lows[i-1])
            if i >= 2:
                sar = min(sar, lows[i-2])
        else:
            sar = max(sar, highs[i-1])
            if i >= 2:
                sar = max(sar, highs[i-2])
        # Check for reversal
        if uptrend:
            if lows[i] < sar:
                uptrend = False
                sar = ep
                ep = lows[i]
                af = step
            else:
                if highs[i] > ep:
                    ep = highs[i]
                    af = min(af + step, max_step)
        else:
            if highs[i] > sar:
                uptrend = True
                sar = ep
                ep = highs[i]
                af = step
            else:
                if lows[i] < ep:
                    ep = lows[i]
                    af = min(af + step, max_step)
        out.append(sar)
    return out

def atr(highs: Sequence[float], lows: Sequence[float], closes: Sequence[float], period: int = 14) -> List[float]:
    """Simple ATR implementation (Wilder's smoothing)."""
    n = min(len(highs), len(lows), len(closes))
    if n == 0:
        return []
    trs: List[float] = []
    prev_close = float(closes[0])
    for i in range(n):
        h = float(highs[i])
        l = float(lows[i])
        tr = max(h - l, abs(h - prev_close), abs(l - prev_close))
        trs.append(tr)
        prev_close = float(closes[i])
    out: List[float] = []
    atr_val: float | None = None
    for i, tr in enumerate(trs):
        if i == period - 1 and atr_val is None:
            atr_val = sum(trs[:period]) / period
        elif i >= period:
            atr_val = ((atr_val * (period - 1)) + tr) / period  # Wilder's smoothing
        if atr_val is None:
            out.append(tr)  # warm-up
        else:
            out.append(atr_val)
    return out

def psar(high_low: Sequence[Tuple[float, float]], step: float = 0.02, max_step: float = 0.2) -> List[float]:
    """Parabolic SAR (simplified). Input: list of (high, low). Returns list of SAR values."""
    n = len(high_low)
    if n == 0:
        return []
    highs = [float(h) for h, _ in high_low]
    lows = [float(l) for _, l in high_low]
    # Initialize trend based on first two candles
    uptrend = True
    if n > 1:
        uptrend = highs[1] >= highs[0]
    af = step
    ep = highs[0] if uptrend else lows[0]
    sar = lows[0] if uptrend else highs[0]
    out: List[float] = [sar]
    for i in range(1, n):
        prev_sar = sar
        # Update SAR
        sar = prev_sar + af * (ep - prev_sar)
        # Ensure SAR is within previous two periods' range
        if uptrend:
            sar = min(sar, lows[i-1])
            if i >= 2:
                sar = min(sar, lows[i-2])
        else:
            sar = max(sar, highs[i-1])
            if i >= 2:
                sar = max(sar, highs[i-2])
        # Check for reversal
        if uptrend:
            if lows[i] < sar:
                uptrend = False
                sar = ep
                ep = lows[i]
                af = step
            else:
                if highs[i] > ep:
                    ep = highs[i]
                    af = min(af + step, max_step)
        else:
            if highs[i] > sar:
                uptrend = True
                sar = ep
                ep = highs[i]
                af = step
            else:
                if lows[i] < ep:
                    ep = lows[i]
                    af = min(af + step, max_step)
        out.append(sar)
    return out
