# 15 Must-Know Theoretical Questions & Answers: Regression & Data Analysis

This study sheet contains 15 foundational theoretical questions and answers derived from linear regression analysis, correlation theory, residual diagnostics, and structural break modeling.

---

### Q1: What is the primary objective of Simple Linear Regression?
**Answer:**  
Simple Linear Regression models the relationship between a single independent variable ($X$, or predictor/explanatory variable) and a dependent variable ($Y$, or outcome variable) by fitting a straight line through observed data points. The goal is to minimize the sum of squared differences (residuals) between actual data points and predicted values.

---

### Q2: What do the slope ($\beta_1$) and intercept ($\beta_0$) represent in an economic consumption model ($\hat{Y} = \beta_1 X + \beta_0$)?
**Answer:**  
* **Slope ($\beta_1$):** Represents the **Marginal Propensity to Consume (MPC)**—the change in consumption spending for every 1-unit increase in disposable income.
* **Intercept ($\beta_0$):** Represents **Autonomous Consumption**—the baseline level of consumption spending when disposable income ($X$) is zero.

---

### Q3: What is the conceptual and mathematical difference between the error term ($\varepsilon$) and a residual ($e$)?
**Answer:**  
* **Unobserved Error Term ($\varepsilon_i$):** The theoretical, true disturbance in the population regression equation ($Y_i = \beta_0 + \beta_1 X_i + \varepsilon_i$). It represents all unmeasured factors affecting $Y$ across the entire population and can never be directly observed.
* **Calculated Residual ($e_i$):** The empirical sample estimate of the error term ($e_i = Y_i - \hat{Y}_i$). It measures the vertical distance between an actual sample data point ($Y_i$) and the estimated sample regression line ($\hat{Y}_i$).

---

### Q4: What does a positive residual vs. a negative residual signify in practice?
**Answer:**  
* **Positive Residual ($e_i > 0$):** The actual observed value ($Y_i$) is **greater** than the model’s fitted prediction ($\hat{Y}_i$), meaning the model *underpredicted* the outcome.
* **Negative Residual ($e_i < 0$):** The actual observed value ($Y_i$) is **less** than the model’s fitted prediction ($\hat{Y}_i$), meaning the model *overpredicted* the outcome.

---

### Q5: What is the difference between Pearson's Correlation Coefficient ($r$) and the Coefficient of Determination ($R^2$)?
**Answer:**  
* **Correlation ($r$):** Measures both the **direction** ($+1$ to $-1$) and the **strength** of a linear relationship between two continuous variables.
* **R-Squared ($R^2$):** Measures the **proportion of variance** in the dependent variable ($Y$) that is explained by the independent variable ($X$) in the regression model. It ranges from $0$ to $1$ ($0\%$ to $100\%$). In simple linear regression, $R^2 = r^2$.

---

### Q6: Why does a correlation coefficient of $r = 0$ NOT necessarily mean there is no relationship between two variables?
**Answer:**  
Pearson's correlation coefficient ($r$) only evaluates **linear (straight-line)** relationships. If the relationship is strongly non-linear (e.g., quadratic U-shaped or oscillating M-shaped), positive and negative movements balance out, resulting in $r \approx 0$. Visual tools like scatter plots are essential to detect structural non-linear dependencies that $r$ misses.

---

### Q7: If you scale a dataset by dividing $Y$ by 1,000 (e.g., converting millions to billions), how does it impact the correlation coefficient ($r$)?
**Answer:**  
It has **no impact**. Correlation is scale-invariant because it relies on standard scores ($z$-scores). Dividing or multiplying variables by a positive constant scales both covariance and standard deviations proportionally, leaving $r$ completely unchanged.

---

### Q8: What does a high $R^2$ value (e.g., $R^2 = 0.659$) tell us about a model, and what does it NOT tell us?
**Answer:**  
* **What it tells us:** Income explains $65.9\%$ of the variance in consumption spending across the sample.
* **What it does NOT tell us:** It does not prove **causation**, nor does it guarantee that the model is free of missing variable bias, non-linearities, or structural regime breaks over time.

---

### Q9: Why is the order of arguments critical in Excel's `=SLOPE(known_y's, known_x's)` function?
**Answer:**  
Regression is asymmetrical: predicting $Y$ from $X$ yields a different line than predicting $X$ from $Y$. Excel requires the dependent variable ($Y$, outcome) range as the first argument and the independent variable ($X$, predictor) range as the second argument. Swapping them will calculate an incorrect slope ($\frac{1}{\beta_1} \cdot R^2$ instead of $\beta_1$).

---

### Q10: What is a "Structural Regime Shift" (or Structural Break) in residual analysis?
**Answer:**  
A structural break occurs when the parameters governing a process change abruptly over time due to an exogenous macroeconomic shock or policy change. On a residual plot over time, it presents as a block shift—where residuals remain consistently positive for one period and then jump to being consistently negative in another period.

---

### Q11: Which fundamental Gauss-Markov assumption of linear regression is violated when residuals show a non-random block pattern over time?
**Answer:**  
It violates the assumption of **independent and identically distributed (i.i.d.) errors**, specifically the assumption of **no autocorrelation** ($\text{Cov}(\varepsilon_t, \varepsilon_{t+k}) = 0$). Systematic grouping of residuals indicates that errors in one time period carry information about errors in subsequent periods.

---

### Q12: How does missing variable bias affect a simple linear regression model?
**Answer:**  
If an omitted factor (e.g., interest rates or credit conditions) influences the dependent variable ($Y$) and is correlated with time or income, the model forces the omitted effect into the residuals. This leads to biased slope estimates ($\beta_1$) and non-random patterns in the residual series over time.

---

### Q13: Why do two observations with the exact same independent variable ($X = 210$) yield identical fitted values ($\hat{Y}$) even if their actual values ($Y$) are completely different?
**Answer:**  
The simple linear regression line ($\hat{Y} = \beta_1 X + \beta_0$) is a deterministic mathematical function of $X$. For any fixed input of $X$, the formula outputs a single, constant point on the regression line regardless of the historical year or context. All variation not explained by $X$ is captured entirely by the residual ($e = Y - \hat{Y}$).

---

### Q14: What is a Dummy Variable, and how is it used to test for a structural break across two periods (e.g., 2024 vs. 2025)?
**Answer:**  
A dummy variable ($D_t$) is a binary indicator variable taking values of $0$ or $1$ (e.g., $D_t = 0$ for 2024, $D_t = 1$ for 2025). When added to a regression model ($Y_t = \beta_0 + \beta_1 X_t + \beta_2 D_t + u_t$), the coefficient $\beta_2$ measures the exact vertical shift in intercept between the two periods. If $\beta_2$ is statistically significant, it confirms a structural break occurred.

---

### Q15: Why does correlation NOT imply causation in economic data analysis?
**Answer:**  
A strong correlation between $X$ and $Y$ merely indicates that the two variables move together statistically. It does not establish the direction of influence, nor does it rule out **reverse causality** (e.g., consumption driving income) or **spurious correlation** caused by a third, unobserved confounding variable (e.g., monetary policy, credit access, or consumer confidence).