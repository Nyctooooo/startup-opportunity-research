# Unit Economics Requirements

Include every item below when evaluating an idea. Label every unverified input as `Estimate` or `Assumption`.

## Required Elements
1. **Price hypothesis**: state the proposed price and billing model, with the source of each comparable price.
2. **Per-customer economics**:
   - Revenue per customer (per month or per transaction)
   - Variable cost per customer
   - Contribution margin (`revenue - variable cost`, in currency and `%`)
   - Monthly fixed cost
3. **Break-even**:
   ```text
   break_even_customers = fixed_cost / contribution_per_customer
   ```
   If contribution per customer is zero or negative, report **no break-even**.
4. **Capacity limit**: founder hours per customer and the maximum customers/month allowed by the founder's available hours.
5. **Lifecycle metrics**: acquisition cost (CAC), churn and payment delay. Mark each as `unknown` where unmeasured.
6. **Sensitivity cases**: show **low**, **base** and **high** cases, and name the one assumption that moves the result most.
7. **Macro factors**: include a macroeconomic factor only if you state its direct path to demand, price, cost or financing.
