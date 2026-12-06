---
title: "Poisson Summation: A Lattice and Its Reciprocal"
topic: math-methods
summary: "How periodizing a function turns its Fourier coefficients into samples of its transform—and what that reveals about Gaussian sums and sine bases."
---

Poisson summation is a remarkable trade: an infinite sum of values of a function on a lattice becomes an infinite sum of values of its Fourier transform on the reciprocal lattice. It is useful for evaluating sums, changing the rate at which they converge, and understanding why certain Fourier bases do—or do not—span all functions on an interval.

## Fixing the convention

Use the Fourier transform pair

$$
\widehat{g}(q)=\int_{-\infty}^{\infty}g(x)e^{2\pi i qx}\,dx,
\qquad
g(x)=\int_{-\infty}^{\infty}\widehat{g}(q)e^{-2\pi i qx}\,dq.
$$

With this sign convention, the unit-lattice Poisson summation formula is

$$
\sum_{n\in\mathbb Z}g(x+n)
=
\sum_{m\in\mathbb Z}\widehat{g}(m)e^{-2\pi i mx}.
$$

For now, take $g$ to be a Schwartz function: smooth, with it and all its derivatives decaying faster than any power. This guarantees the sums and Fourier series below behave well. There are useful extensions to less regular functions, but convergence at discontinuities then needs care. The signs and factors of $2\pi$ in the formula depend on the Fourier convention, so it is worth stating that convention first.

## Why periodizing produces Fourier samples

Add up all integer translates of $g$:

$$
P(x)=\sum_{n\in\mathbb Z}g(x+n).
$$

Shifting $x$ by one only relabels the summation index, so $P(x+1)=P(x)$. It is therefore a periodic function, and we can expand it in a Fourier series:

$$
P(x)=\sum_{m\in\mathbb Z}c_m e^{-2\pi i mx}.
$$

The coefficient for frequency $m$ is

$$
\begin{aligned}
c_m
&=\int_0^1 P(x)e^{2\pi i mx}\,dx\\
&=\sum_{n\in\mathbb Z}\int_0^1g(x+n)e^{2\pi i mx}\,dx\\
&=\int_{-\infty}^{\infty}g(y)e^{2\pi i my}\,dy\\
&=\widehat{g}(m).
\end{aligned}
$$

In the third line, each shifted interval $[n,n+1]$ tiles the real line. The exponential is unchanged by the integer shift because $m$ is an integer. Thus the Fourier coefficients of the periodized function are precisely the integer samples of $\widehat{g}$, which gives the formula.

For a lattice with spacing $L>0$, the same argument gives

$$
\sum_{n\in\mathbb Z}g(x+nL)
=
\frac{1}{L}\sum_{m\in\mathbb Z}
\widehat{g}\!\left(\frac{m}{L}\right)e^{-2\pi i mx/L}.
$$

The reciprocal spacing $1/L$ is the key: a wider lattice in position corresponds to more closely spaced samples in frequency.

## A Gaussian identity

Gaussians are especially revealing because their Fourier transforms are Gaussians too. For $\tau>0$, let

$$
g(x)=e^{-\pi x^2/\tau},
\qquad
\widehat{g}(q)=\sqrt{\tau}\,e^{-\pi\tau q^2}.
$$

Setting $x=0$ in Poisson summation gives

$$
\sum_{n\in\mathbb Z}e^{-\pi n^2/\tau}
=
\sqrt{\tau}\sum_{m\in\mathbb Z}e^{-\pi\tau m^2}.
$$

This is a form of Jacobi’s theta transformation. Its practical value is that it exchanges a slowly converging sum for a rapidly converging one. When $\tau$ is small, the terms on the left decay rapidly, while those on the right decay slowly; for large $\tau$, the roles reverse. Choose the side with the faster-decaying terms to evaluate the sum efficiently.

## The Dirac comb and completeness

Poisson summation also has a distributional version. Applying it to a Dirac delta gives the identity

$$
\sum_{n\in\mathbb Z}e^{2\pi i nx}
=
\sum_{n\in\mathbb Z}\delta(x-n).
$$

This says that a perfectly periodic train of point masses—the Dirac comb—can also be represented as a sum of complex exponentials. “Distributional” means the equality is understood after integrating both sides against a sufficiently smooth test function, rather than as an ordinary pointwise equality.

That identity can test whether an orthonormal family on $(0,1)$ is complete. A complete family must reproduce the delta function in its closure relation:

$$
\sum_j u_j(x)u_j(x')=\delta(x-x').
$$

Consider first $u_n(x)=\sqrt{2}\sin(2\pi nx)$, for $n=1,2,\ldots$. These functions are orthonormal, but their closure kernel is

$$
\sum_{n=1}^{\infty}u_n(x)u_n(x')
=
\frac{1}{2}\left[
\delta(x-x')-\delta\!\left(x-(1-x')\right)
\right],
\qquad 0<x,x'<1.
$$

The reflected delta term is the warning: this is not the identity kernel. Every function in the family changes sign under reflection about the midpoint, $u_n(1-x)=-u_n(x)$. The family therefore spans only the part of a function that is antisymmetric about $x=\tfrac12$.

Now halve the frequencies and take $v_n(x)=\sqrt{2}\sin(\pi nx)$. The corresponding image terms lie at even integer translates; none of the reflected images passes through the interior of the unit interval. The closure relation becomes

$$
\sum_{n=1}^{\infty}v_n(x)v_n(x')=\delta(x-x'),
\qquad 0<x,x'<1.
$$

So $\{\sqrt{2}\sin(\pi nx)\}_{n\ge1}$ is a complete orthonormal basis for $L^2(0,1)$, while the higher-frequency family is not. Both are orthonormal; only one has enough functions to represent an arbitrary square-integrable function.

## The unifying idea

Periodization converts a function on the line into a periodic one. Fourier analysis of that periodic sum samples the transform on a reciprocal lattice. The same lattice of images, interpreted distributionally, also explains the closure kernels of Fourier bases on finite intervals. In both settings, Poisson summation makes the geometry of a lattice visible in frequency space.
