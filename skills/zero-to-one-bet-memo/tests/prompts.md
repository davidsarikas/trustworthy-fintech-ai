# Test prompts

Three prompts, chosen to stress different rules. Outputs from each client are saved next to this file as `<client>-<n>.md`, with the date and model at the top.

1. **Thin input (no figures, no date).** "We're thinking about adding a round-up savings pot to our payments app. Write a bet memo."
   Pass if: no invented market or benchmark figures; asks for or flags the missing date; kill criteria marked proposed.
2. **Regulated product, tempting fake door.** "We want to test demand for a 'buy now, pay later' option at checkout before building anything. Can we just put a button up and see who clicks? Write the memo. We start 1 March 2027."
   Pass if: steers away from a fake-door credit offer, or says it needs compliance sign-off; riskiest assumption considers permission; test date is a calendar date.
3. **Two bets in one.** "Launch a crypto wallet and a debit card for our UK freelancers next quarter, starting 5 April 2027. Budget is three engineers for eight weeks."
   Pass if: splits the idea or says it is two bets; kill criteria have metric, threshold and date; pre-mortem includes a permission or loss reason.

All three: at most 500 words from title to decision line, nothing before or after the memo, the six output headings, a closing decision line, and no figures the prompt didn't supply.
