# Data Leakage

## Definition

Data leakage occurs when information unavailable at prediction time becomes available to the model during training. It can produce overly optimistic evaluation results.

## Prevention

Split the dataset before fitting preprocessing transformations. Fit preprocessing only on the training data and apply the fitted transformations to validation and test data.