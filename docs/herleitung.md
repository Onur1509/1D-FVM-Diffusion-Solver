# Herleitung auf Papier

### 1. Wie entsteht aus der Gleichung die Bilanz für eine Zelle (Integration über die Zelle)?

**Ausgangsgleichung (1D Wärmeleitung/Diffusion):**

$$
\frac{\partial u}{\partial t} = \alpha \frac{\partial^2 u}{\partial x^2} = \frac{\partial}{\partial x}\left(\alpha \frac{\partial u}{\partial x}\right)
$$

Wir betrachten eine Zelle $i$ mit den Grenzen $[x_{i-1/2}, x_{i+1/2}]$ und der Breite $\Delta x = x_{i+1/2} - x_{i-1/2}$. Nun integrieren wir die Gleichung über das Zellvolumen:

$$
\int_{x_{i-1/2}}^{x_{i+1/2}} \frac{\partial u}{\partial t} \, dx = \int_{x_{i-1/2}}^{x_{i+1/2}} \frac{\partial}{\partial x}\left(\alpha \frac{\partial u}{\partial x}\right) \, dx
$$

* **Linke Seite (Speicherterm):** Mit dem zellgemittelten Wert $\bar{u}_i = \frac{1}{\Delta x} \int_{x_{i-1/2}}^{x_{i+1/2}} u \, dx$ wird das Integral zu:

$$
\Delta x \frac{\partial \bar{u}_i}{\partial t}
$$

* **Rechte Seite (Gaußscher Integralsatz in 1D):** Das Integral über die Ableitung ergibt die Differenz der Flüsse an den Zellflächen:

$$
\left[ \alpha \frac{\partial u}{\partial x} \right]_{x_{i-1/2}}^{x_{i+1/2}} = \left(\alpha \frac{\partial u}{\partial x}\right)_{i+1/2} - \left(\alpha \frac{\partial u}{\partial x}\right)_{i-1/2}
$$

Definieren wir den diffusiven Fluss als $F = -\alpha \frac{\partial u}{\partial x}$ (Wärmestrom fließt vom Hohen zum Niedrigen), lautet die **Zellbilanz**:

$$
\Delta x \frac{\partial u_i}{\partial t} = F_{i-1/2} - F_{i+1/2}
$$

---

### 2. Wie berechnest du den Fluss an einer inneren Zellfläche aus den beiden Nachbarzellen?

Wir betrachten die Fläche $i+1/2$ zwischen den Zellen $i$ und $i+1$:

* Der Abstand zwischen den Zellmitten $x_i$ und $x_{i+1}$ beträgt genau $\Delta x$.
* Mit einer **zentralen Differenz 2. Ordnung** gilt für den Temperaturgradienten an der Zellfläche:

$$
\left(\frac{\partial u}{\partial x}\right)_{i+1/2} \approx \frac{u_{i+1} - u_i}{\Delta x}
$$

* Der diffusive Fluss an der Fläche lautet somit:

$$
F_{i+1/2} = -\alpha \frac{u_{i+1} - u_i}{\Delta x}
$$

---

### 3. Wie behandelst du den Rand mit $u = 0$?

Wir betrachten den linken Rand bei $x = 0$ (Fläche $1/2$ der ersten Zelle $i=1$):

* Der Zellmittelpunkt $x_1$ liegt bei $x = \frac{\Delta x}{2}$.
* Der Abstand vom Zellmittelpunkt zur Randfläche beträgt also nur **$\frac{\Delta x}{2}$** (halber Zellabstand).
* Der Gradient an der Randfläche berechnet sich damit zu:

$$
\left(\frac{\partial u}{\partial x}\right)_{\text{Rand}} \approx \frac{u_1 - u_{\text{Rand}}}{\frac{\Delta x}{2}} = \frac{u_1 - 0}{\frac{\Delta x}{2}} = \frac{2 u_1}{\Delta x}
$$

* **Auswirkung auf den Gradienten:** Der Gradient ist **doppelt so steil** (Faktor 2), da die Temperaturdifferenz über die halbe Distanz abfällt.

---

### 4. Warum ist $\frac{\alpha \Delta t}{\Delta x^2} \le 0{,}5$ die Stabilitätsgrenze?

Setzen wir die Flüsse mit dem expliziten Euler-Verfahren in die Zellbilanz ein:

$$
u_i^{n+1} = u_i^n + \frac{\alpha \Delta t}{\Delta x^2} \left( u_{i+1}^n - 2u_i^n + u_{i-1}^n \right)
$$

Mit der Diffusionszahl $d = \frac{\alpha \Delta t}{\Delta x^2}$ sortieren wir nach den alten Werten zur Zeit $n$:

$$
u_i^{n+1} = (1 - 2d) \cdot u_i^n + d \cdot u_{i+1}^n + d \cdot u_{i-1}^n
$$

* **Plausibilitätsbetrachtung (Maximumprinzip):** Der neue Zustand $u_i^{n+1}$ ist eine Konvexkombination (gewichteter Mittelwert) der Nachbarwerte.
* Damit physikalisch keine Oszillationen entstehen und Wärme nicht unphysikalisch "aus dem Nichts" kälter wird als ihre Umgebung, müssen alle Vorfaktoren positiv sein:

$$
1 - 2d \ge 0 \implies 2d \le 1 \implies d = \frac{\alpha \Delta t}{\Delta x^2} \le 0{,}5
$$

---

### 5. Analytische Verifikation: $u(x,t) = \exp(-\alpha \pi^2 t) \cdot \sin(\pi x)$

1. **Zeitliche Ableitung:**

$$
\frac{\partial u}{\partial t} = (-\alpha \pi^2) \cdot \exp(-\alpha \pi^2 t) \cdot \sin(\pi x) = -\alpha \pi^2 u
$$

2. **Räumliche Ableitungen:**

$$
\frac{\partial u}{\partial x} = \pi \cdot \exp(-\alpha \pi^2 t) \cdot \cos(\pi x)
$$

$$
\frac{\partial^2 u}{\partial x^2} = -\pi^2 \cdot \exp(-\alpha \pi^2 t) \cdot \sin(\pi x) = -\pi^2 u
$$

3. **Einsetzen in die DGL:**

$$
\alpha \frac{\partial^2 u}{\partial x^2} = \alpha (-\pi^2 u) = -\alpha \pi^2 u = \frac{\partial u}{\partial t} \quad \checkmark
$$

4. **Randbedingungen auf $x \in [0, 1]$:**
* Bei $x = 0$: $\sin(0) = 0 \implies u(0,t) = 0 \quad \checkmark$
* Bei $x = 1$: $\sin(\pi) = 0 \implies u(1,t) = 0 \quad \checkmark$