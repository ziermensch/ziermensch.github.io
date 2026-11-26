---
title: Example post (template)
description: A template showing what a post can contain. Copy this file to start a new one.
draft: true
---

This is a **template**. It stays private while `draft: true` is set above. To write a
real post, copy this file to `posts/YYYY-MM-DD-your-slug.md`, change the title, and
delete the `draft` line when it is ready.

## Math

Inline math works like LaTeX: the Langevin equation $dX_t = -\nabla U(X_t)\,dt + \sqrt{2}\,dW_t$
has stationary density $p(x) \propto e^{-U(x)}$.

Display math uses double dollars:

$$
D_{\mathrm{KL}}(\mathbb{P}\,\|\,\mathbb{Q}) = \mathbb{E}_{\mathbb{P}}\!\left[\frac{1}{2}\int_0^T \lVert b_t - \tilde b_t \rVert^2 \, dt\right].
$$

## Code

```python
def sglrw_step(x, grad, lr, rng):
    ...
```

## Figures, quotes and footnotes

Put images in `posts/img/` (or anywhere in the site) and reference them with an absolute path:
`![Caption](/posts/img/figure.png)`.

> A blockquote for emphasis.

Footnotes work too.[^1]

[^1]: Like this one.
