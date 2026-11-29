# Simple Guide to Regression & Data Analysis

---

## Part 1: Core Concepts Made Simple

Before looking at formulas or spreadsheets, let's understand the core intuition behind linear regression.

### 1. What is Linear Regression?
Imagine you are trying to guess someone's weight based on their height. Generally, taller people weigh more. 
* **Dependent Variable ($Y$):** The outcome you want to predict (e.g., Household Consumption).
* **Independent Variable ($X$):** The factor you use to make the prediction (e.g., Disposable Income).

Linear regression draws a **single straight line** through a scatter plot of data points so that the line sits as close to as many points as possible. That line is your prediction rule.

---

### 2. The Line Equation: $\hat{Y} = \beta_1 X + \beta_0$

The formula for the regression line is:
$$\hat{Y} = \beta_1 X + \beta_0$$

* **Fitted / Predicted Value ($\hat{Y}$):** What the model *thinks* consumption should be given a certain income level.
* **Slope ($\beta_1$):** How much $Y$ changes when $X$ increases by 1 unit. 
  * *In economics:* This is called the **Marginal Propensity to Consume (MPC)**—the fraction of every extra dollar of income that a household spends.
* **Intercept ($\beta_0$):** The starting point on the vertical axis when $X = 0$. 
  * *In economics:* This is **Autonomous Consumption**—how much households must spend (on basics like food and housing) even if they have zero income.

---

### 3. What is a Residual ($e$)?
No straight line predicts reality perfectly. 
$$\text{Residual } (e) = \text{Actual Value } (Y) - \text{Fitted Value } (\hat{Y})$$

* **Positive Residual ($e > 0$):** Actual spending was **higher** than the model predicted.
* **Negative Residual ($e < 0$):** Actual spending was **lower** than the model predicted.
* **Difference between Error Term ($\varepsilon$) and Residual ($e$):**
  * **Error Term ($\varepsilon$):** The true, theoretical unobserved difference in the entire real-world population ($Y = \beta_0 + \beta_1 X + \varepsilon$). We can never see $\varepsilon$ directly.
  * **Residual ($e$):** The calculated difference we measure using our specific sample dataset ($e = Y - \hat{Y}$).

---

### 4. Correlation ($r$) vs. R-Squared ($R^2$)

* **Correlation Coefficient ($r$):** Measures the direction and strength of a **straight-line** connection between two variables (ranges from $-1$ to $+1$).
* **R-Squared ($R^2$):** Tells you the **percentage of variance** in $Y$ that is explained by $X$ (ranges from $0$ to $1$, or $0\%$ to $100\%$). Mathematically, $R^2 = r^2$.

---

# Part 2: Question-by-Question Breakdown

Below is every section of the assignment, explaining **what was asked**, **the answer given**, and **why that answer is correct**.

---

## Task 1: Correlation & Shape Classification (Sheet: "Relationship Shapes")

### The Question
Enter `=CORREL($A$6:$A$14, B6:B14)` for four different series (A, B, C, D) against $X$, classify their shapes, and explain why Series C and D tell us more than their near-zero correlations.

### The Answers & Reasons

| Series | Correlation ($r$) | Shape / Classification | Meaning |
| :--- | :--- | :--- | :--- |
| **Series A** | $+0.976$ | Strong Positive Linear | As $X$ goes up, $Y$ steadily goes up in a straight line. |
| **Series B** | $-0.976$ | Strong Negative Linear | As $X$ goes up, $Y$ steadily goes down in a straight line. |
| **Series C** | $0.000$ | Non-linear (U-shape / Parabola) | Symmetric curve ($Y = X^2 + 6$). |
| **Series D** | $-0.018$ | Non-linear (M-shape / Wave) | Double-peak oscillating pattern. |

#### Why near-zero correlation isn't enough:
* **The Reason:** Correlation ($r$) **only measures straight-line relationships**. 
* In **Series C**, $Y$ decreases when $X$ is negative, then increases when $X$ is positive. The downward linear trend on the left perfectly cancels out the upward linear trend on the right, driving $r$ to $0.000$.
* **Takeaway:** A correlation of $0$ does **not** mean "no relationship"—it just means "no *linear* relationship." You must always draw a **scatter plot** to see non-linear patterns.

---

## Task 2: Monthly Data Calculations (Sheet: "Monthly Data")

### The Question
Complete the highlighted cells for income ($X$) and consumption ($Y$) from Jan 2024 to Dec 2025 using Excel formulas.

### Formulas & Explanations

1. **Consumption (billions)** in `E6`:
   * **Formula:** `=D6/1000`
   * **Why:** Column D is in *millions*. $1 \text{ billion} = 1,000 \text{ millions}$, so dividing by $1,000$ changes the units without changing the underlying value.

2. **Slope** in `H8`:
   * **Formula:** `=SLOPE(D6:D29, C6:C29)`
   * **Result:** `0.700`
   * **Why:** Calculates how much consumption increases per 1-unit increase in income. In Excel, the dependent variable $Y$ (`D6:D29`) must be entered **before** $X$ (`C6:C29`). The MPC is $0.700$, meaning households spend $70\%$ of any extra income.

3. **Intercept** in `H9`:
   * **Formula:** `=INTERCEPT(D6:D29, C6:C29)`
   * **Result:** `25.000`
   * **Why:** Calculates baseline spending when income is zero ($\beta_0 = 25$ million).

4. **R Square** in `H10`:
   * **Formula:** `=RSQ(D6:D29, C6:C29)`
   * **Result:** `0.659` (or $65.9\%$)
   * **Why:** Income accounts for $65.9\%$ of the variation in monthly consumption.

5. **Fitted Consumption (millions)** in `F6`:
   * **Formula:** `=$H$8*C6 + $H$9`
   * **Why:** Plugs the month's income (`C6`) into the linear regression equation ($\hat{Y} = 0.700 \times X + 25$).

6. **Residual (millions)** in `G6`:
   * **Formula:** `=D6 - F6`
   * **Why:** Subtracts fitted consumption ($\hat{Y}$) from actual consumption ($Y$).

7. **Checking `=D6 - G6` in Column H:**
   * **Formula:** `=D6 - G6`
   * **Why:** Since $\text{Residual} = Y - \hat{Y}$, doing $Y - (Y - \hat{Y})$ equals $\hat{Y}$ (Fitted Consumption).

---

## Task 3: Comparing July 2024 vs. July 2025

### The Question
Compare actual consumption, fitted consumption, and residuals for July 2024 (`jul 24`) and July 2025 (`jul 25`).

### Comparison Table

| Month | Real Disposable Income ($X$) | Actual Consumption ($Y$) | Fitted Consumption ($\hat{Y}$) | Residual ($e = Y - \hat{Y}$) |
| :--- | :--- | :--- | :--- | :--- |
| **July 2024** | $210$ million | $194.0$ million | $172.0$ million | **$+22.0$ million** |
| **July 2025** | $210$ million | $150.0$ million | $172.0$ million | **$-22.0$ million** |

### Why Are These Results Happening?
1. **Identical Fitted Values ($172.0$M):** Income was $210$M in both months. Because the simple regression model relies *only* on income, it outputs the exact same prediction ($\hat{Y} = 0.700 \times 210 + 25 = 172.0$) for both years.
2. **Opposite Residuals ($\pm 22.0$M):** 
   * In **July 2024**, households spent $22$M *more* than expected based on income.
   * In **July 2025**, households spent $22$M *less* than expected based on income.
   * **Conclusion:** Income alone cannot explain why spending crashed in 2025. Something outside the simple model changed between 2024 and 2025.

---

## Task 4: Time-Series Residual Chart & Structural Break

### The Question
Plot Residuals vs. Months on a Line Chart with Markers. Describe the pattern relative to zero, provide an economic explanation (Group 2 topic: Credit availability), and propose a way to test it.

```
       Residual Pattern (2024 vs. 2025)

 +25 |   /---\_/---\
     |  /           \  <-- 2024: All Residuals POSITIVE
   0 |-------------------------------------- (Zero Line)
     |               \      /---\_/---\
 -25 |                \----/           \ <-- 2025: All Residuals NEGATIVE
     +--------------------------------------
       Jan 24        Dec 24  Jan 25       Dec 25
```

### The Analysis & Explanation

1. **Pattern Relative to Zero:**
   * **2024:** Residuals are **consistently positive** (mean $+17.17$M). The model underestimates spending every month.
   * **2025:** Residuals drop dramatically around Jan 2025 and stay **consistently negative** (mean $-17.17$M). The model overestimates spending every month.
   * **Statistical Term:** This is a **Structural Regime Shift** (or Step-Level Shift). The errors are not randomly scattered around zero; they shift downward as a block.

2. **Economic Explanation (Group 2 Focus: Credit Conditions):**
   * **Hypothesis:** Between late 2024 and early 2025, borrowing became harder or more expensive (e.g., central banks raised interest rates, or banks tightened credit limits). 
   * Even though households had the same income in 2025 as in 2024, they could no longer rely on credit to finance additional spending, forcing consumption downward.

3. **How to Test / Investigate This Hypothesis:**
   * **Method:** Run a **Multiple Regression** (or Chow Test) that includes a **Credit Index Variable** or a **Dummy Variable** ($D_t$, where $2024 = 0$ and $2025 = 1$):
     $$C_t = \alpha + \beta Y_t + \gamma \text{Credit}_t + u_t$$
   * If the coefficient $\gamma$ for credit is negative and statistically significant, it proves that credit conditions caused the downward shift in spending during 2025.

---

# Part 3: How Everything Fits Together

```
+-----------------------------------------------------------------------+
| 1. KEYNESIAN THEORY                                                   |
|    "Income drives consumption, but households save some (MPC < 1)."   |
+-----------------------------------------------------------------------+
                                  |
                                  v
+-----------------------------------------------------------------------+
| 2. SIMPLE LINEAR REGRESSION MODEL                                     |
|    Consumption = 0.700*(Income) + 25  (R² = 65.9%)                    |
|    * Explains overall linear trend well, but misses year-to-year shifts. |
+-----------------------------------------------------------------------+
                                  |
                                  v
+-----------------------------------------------------------------------+
| 3. RESIDUAL DIAGNOSTICS                                               |
|    Residual = Actual Spending - Model's Prediction                    |
|    * Plotting residuals over time reveals a structural drop in 2025.  |
+-----------------------------------------------------------------------+
                                  |
                                  v
+-----------------------------------------------------------------------+
| 4. EXTENDED RESEARCH HYPOTHESIS                                       |
|    * Income alone isn't enough. External shocks (tighter credit)      |
|      caused spending to drop in 2025 despite identical income levels.   |
+-----------------------------------------------------------------------+
```

1. **Theory $\rightarrow$ Model:** We started with Keynesian economics, which says income predicts consumption. We tested this using linear regression and found a strong slope ($\text{MPC} = 0.700$) and high $R^2$ ($65.9\%$).
2. **Model $\rightarrow$ Residuals:** A simple linear model isn't perfect. By looking at **residuals**, we saw that the model failed to account for a major shift between 2024 (over-spending) and 2025 (under-spending).
3. **Residuals $\rightarrow$ Advanced Analysis:** Visual plots proved that non-linear patterns and structural breaks hide within summary numbers. To fix the model, we must add macroeconomic factors like credit conditions into a multiple regression.