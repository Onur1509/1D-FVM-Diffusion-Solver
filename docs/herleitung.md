# Herleitung des Finite-Volumen-Verfahrens

Diese Herleitung begründet die Diskretisierung in `src/solver.cpp`. Sie behandelt die Zellbilanz, die Flüsse im Inneren und am Rand, die Stabilitätsgrenze und die analytische Referenzlösung.

**Notation:** Die Zellen werden in der Herleitung mit $i = 1, \dots, N$ nummeriert. Im Code laufen die Indizes von $0$ bis $N-1$. Die Zellbreite ist $\Delta x = 1/N$, die Zellmitten liegen bei $x_i = (i - \tfrac{1}{2})\,\Delta x$.

## 1. Zellbilanz

**Ausgangsgleichung (1D-Wärmeleitung):**

$$
\frac{\partial u}{\partial t} = \alpha \frac{\partial^2 u}{\partial x^2} = \frac{\partial}{\partial x}\left(\alpha \frac{\partial u}{\partial x}\right)
$$

Betrachtet wird eine Zelle $i$ mit den Grenzen $[x_{i-1/2}, x_{i+1/2}]$ und der Breite $\Delta x = x_{i+1/2} - x_{i-1/2}$. Die Gleichung wird über die Zelle integriert:

$$
\int_{x_{i-1/2}}^{x_{i+1/2}} \frac{\partial u}{\partial t} \, dx = \int_{x_{i-1/2}}^{x_{i+1/2}} \frac{\partial}{\partial x}\left(\alpha \frac{\partial u}{\partial x}\right) \, dx
$$

- **Linke Seite (Speicherterm):** Mit dem zellgemittelten Wert $\bar{u}_i = \frac{1}{\Delta x} \int_{x_{i-1/2}}^{x_{i+1/2}} u \, dx$ wird das Integral zu
  $$
  \Delta x \, \frac{\partial \bar{u}_i}{\partial t}.
  $$
- **Rechte Seite (Hauptsatz der Integralrechnung, in 1D der Gaußsche Satz):** Das Integral über die Ableitung ergibt die Differenz der Flüsse an den Zellflächen:
  $$
  \left[ \alpha \frac{\partial u}{\partial x} \right]_{x_{i-1/2}}^{x_{i+1/2}} = \left(\alpha \frac{\partial u}{\partial x}\right)_{i+1/2} - \left(\alpha \frac{\partial u}{\partial x}\right)_{i-1/2}
  $$

Der diffusive Fluss wird als $F = -\alpha \frac{\partial u}{\partial x}$ definiert (Wärme fließt vom Hohen zum Niedrigen). Damit lautet die **Zellbilanz**:

$$
\Delta x \, \frac{\partial \bar{u}_i}{\partial t} = F_{i-1/2} - F_{i+1/2}
$$

Die Zellwerte ändern sich also nur durch die Flüsse über die Zellflächen. Das Verfahren ist dadurch konservativ: Was an einer Fläche abfließt, fließt in die Nachbarzelle hinein.

Im Folgenden wird $\bar{u}_i$ mit $u_i$ bezeichnet (Zellwert am Zellmittelpunkt).

## 2. Fluss an einer inneren Zellfläche

Die Fläche $i + \tfrac{1}{2}$ liegt zwischen den Zellen $i$ und $i+1$. Der Abstand der Zellmitten beträgt genau $\Delta x$. Eine zentrale Differenz zweiter Ordnung liefert den Gradienten an der Fläche:

$$
\left(\frac{\partial u}{\partial x}\right)_{i+1/2} \approx \frac{u_{i+1} - u_i}{\Delta x}
$$

Der Fluss an der Fläche ist damit

$$
F_{i+1/2} = -\alpha \, \frac{u_{i+1} - u_i}{\Delta x}.
$$

## 3. Randbehandlung für $u = 0$

Am linken Rand ($x = 0$) liegt die Randfläche nur im halben Abstand zur ersten Zellmitte:

- Die erste Zellmitte liegt bei $x_1 = \frac{\Delta x}{2}$.
- Der Abstand von der Zellmitte zur Randfläche beträgt daher $\frac{\Delta x}{2}$ und nicht $\Delta x$.
- Der Gradient an der Randfläche ist

$$
\left(\frac{\partial u}{\partial x}\right)_{\text{Rand}} \approx \frac{u_1 - u_{\text{Rand}}}{\Delta x / 2} = \frac{u_1 - 0}{\Delta x / 2} = \frac{2\, u_1}{\Delta x}.
$$

Der Gradient ist **doppelt so steil** wie bei einer inneren Fläche, weil die Differenz $u_1 - 0$ auf dem halben Abstand liegt. Für den rechten Rand gilt dasselbe. Wird hier fälschlich $\Delta x$ statt $\Delta x / 2$ verwendet, geht die zweite Ordnung verloren. Das ist die Grundlage des Mutationstests in der CI.

## 4. Stabilitätsgrenze des expliziten Euler-Verfahrens

Setzt man die Flüsse mit dem expliziten Euler-Verfahren in die Zellbilanz ein, folgt für innere Zellen

$$
u_i^{n+1} = u_i^n + \frac{\alpha \, \Delta t}{\Delta x^2} \left( u_{i+1}^n - 2u_i^n + u_{i-1}^n \right).
$$

Mit der Diffusionszahl $d = \frac{\alpha \, \Delta t}{\Delta x^2}$ und nach den alten Werten sortiert:

$$
u_i^{n+1} = (1 - 2d)\, u_i^n + d\, u_{i+1}^n + d\, u_{i-1}^n .
$$

- **Diskretes Maximumprinzip:** Die Gewichte summieren sich zu 1. Sind alle drei Gewichte nicht negativ, ist der neue Wert $u_i^{n+1}$ ein gewichteter Mittelwert der alten Nachbarwerte. Dann können keine neuen Extremwerte entstehen und keine Oszillationen anwachsen.
- Das Gewicht $1 - 2d$ ist nur für $d \le \tfrac{1}{2}$ nicht negativ:

$$
1 - 2d \ge 0 \;\Longrightarrow\; d = \frac{\alpha \, \Delta t}{\Delta x^2} \le \frac{1}{2}.
$$

Dieselbe Grenze ergibt auch die Von-Neumann-Stabilitätsanalyse. Sie ist die Bedingung, die der Konstruktor von `DiffusionSolver1D` prüft.

## 5. Analytische Referenzlösung

Zu zeigen: $u(x,t) = \exp(-\alpha \pi^2 t)\, \sin(\pi x)$ löst die Gleichung samt Anfangs- und Randbedingungen.

1. **Zeitliche Ableitung:**
   $$
   \frac{\partial u}{\partial t} = -\alpha \pi^2 \exp(-\alpha \pi^2 t)\, \sin(\pi x) = -\alpha \pi^2\, u
   $$
2. **Räumliche Ableitungen:**
   $$
   \frac{\partial u}{\partial x} = \pi \exp(-\alpha \pi^2 t)\, \cos(\pi x), \qquad
   \frac{\partial^2 u}{\partial x^2} = -\pi^2 \exp(-\alpha \pi^2 t)\, \sin(\pi x) = -\pi^2\, u
   $$
3. **Einsetzen in die Differentialgleichung:**
   $$
   \alpha \frac{\partial^2 u}{\partial x^2} = -\alpha \pi^2\, u = \frac{\partial u}{\partial t} \quad \checkmark
   $$
4. **Anfangsbedingung:** Für $t = 0$ ist $u(x,0) = \sin(\pi x)$. $\checkmark$
5. **Randbedingungen auf $[0, 1]$:** $u(0,t) = \sin(0)\, e^{(\dots)} = 0$ und $u(1,t) = \sin(\pi)\, e^{(\dots)} = 0$. $\checkmark$

## 6. Zuordnung zum Code

| Herleitung | Code |
|---|---|
| Zellmitten $x_i = (i - \tfrac{1}{2})\,\Delta x$ | `Result::x` in `solve()`, `exact_solution()` |
| Innerer Fluss (Abschnitt 2) | erste Schleife in `DiffusionSolver1D::step()` |
| Randfluss mit $\Delta x / 2$ (Abschnitt 3) | Randflächen in `step()` |
| Zellbilanz (Abschnitt 1) | Update-Schleife in `step()` |
| Stabilität $d \le 0{,}5$ (Abschnitt 4) | Prüfung im Konstruktor |
| Referenzlösung (Abschnitt 5) | `exact_solution()`, `l2_error()` |
