import math, json

# Медный кабель ВВГ в воздухе, допустимый ток по ПУЭ, табл. 1.3.6
SECTIONS = [1.5, 2.5, 4, 6, 10, 16, 25, 35]
AMPS = {1: [19, 27, 38, 50, 70, 90, 115, 140],
        3: [19, 25, 35, 42, 55, 75, 95, 120]}
# Максимальный автомат на сечение (с запасом, принятая практика)
MAX_BREAKER = [10, 16, 25, 32, 50, 63, 80, 100]
BREAKERS = [6, 10, 16, 20, 25, 32, 40, 50, 63, 80, 100]
RHO = 0.0195  # Ом·мм²/м, медь в нагретом состоянии


def calc(power_kw, phases, length, cos_phi, line):
    if not (power_kw > 0 and length > 0 and 0.5 <= cos_phi <= 1):
        return json.dumps({"error": "Проверьте данные: мощность и длина больше нуля, cos φ от 0,5 до 1."})
    u = 230 if phases == 1 else 400
    k = 2 if phases == 1 else math.sqrt(3)
    current = power_kw * 1000 / ((1 if phases == 1 else math.sqrt(3)) * u * cos_phi)
    minimum = 2.5 if line == "socket" else 1.5
    for s, iz, top in zip(SECTIONS, AMPS[phases], MAX_BREAKER):
        if s < minimum:
            continue
        breaker = next((b for b in BREAKERS if b >= current), None)
        if breaker is None or breaker > top:
            continue
        drop = k * current * length * RHO * cos_phi / s / u * 100
        if drop <= 4:
            return json.dumps({"current": round(current, 1), "section": s,
                               "breaker": breaker, "drop": round(drop, 1), "limit": iz})
    return json.dumps({"error": "Нагрузка или длина слишком большие для этого калькулятора. Нужен расчёт проектировщика."})
