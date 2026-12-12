# PayPulse business insights

These results describe 10,000 synthetic payment attempts from January through March 2025. The dataset uses fictional banks and assumed failure and retry patterns.

| Question | Finding | Recommended action |
|---|---|---|
| Which method had the highest failure rate? | **Net Banking** had **133 failures in 1,169 attempts (11.38%)**, above the overall rate of 7.73%. UPI had the most failures by count (358) and had a 6.85% failure rate. | Review the Net Banking flow for reliability and track UPI separately for its high volume. |
| Which failure reason was most common? | **Network issue** led with **238 of 773 failures (30.79%)**. Server timeout was second with 203. Together they accounted for **57.05%** of failures. | Review connectivity and timeout events first. Group problem reports by reason so teams can assign them to the right owner. |
| When did the most failures occur? | **19:00–19:59 IST** had the most initial failures (**101**), followed by **20:00–20:59 IST** (**100**). The four hours from 18:00 through 21:59 accounted for **362 failures (46.83%)**. | Schedule closer monitoring for 18:00–22:00 IST. Compare failure rates as well as counts when investigating whether the evening peak is more error-prone. |
| How much payment value was affected? | Initial failures represented **₹1,400,723.53**, or **8.73%** of the **₹16,040,182.19** attempted. Later retries recovered **₹620,619.20** of the initially failed value. | Report initially failed value and recovered value separately. Use these as payment-flow metrics. |
| How effective were retries? | Of **516** payments with a retry, **335 recovered (64.92%)** and **181** still failed. The remaining **257** initial failures had no retry. | Consider offering a retry for temporary network or timeout errors. For insufficient balance or authentication errors, give the user a specific action before trying again. |

Initial status always follows the first attempt. Retry recovery rate is recovered payments divided by attempts that actually received a retry.
