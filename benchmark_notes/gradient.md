# Optimization overview

Optimization is the process of adjusting model parameters to reduce a chosen objective function. The objective measures the discrepancy between predictions and observations. A training procedure begins with an initial set of parameters and repeatedly evaluates the objective on available data. Each update may depend on the current parameters, the learning rate, and the structure of the objective. During training, useful diagnostics include the objective history, the size of parameter updates, and performance on held-out data. Comparing these diagnostics can reveal slow convergence, unstable updates, or a poor choice of hyperparameters. This overview introduces the terminology used in the following section.

## Gradient direction

The gradient points toward steepest ascent; the antigradient points toward steepest descent.

At a given point on a smooth loss surface, the arrows in a diagram illustrate opposite directions. During minimization, it is therefore the negative gradient that determines the direction of the parameter update, provided the learning rate is positive.

![[gradient_direction.png]]