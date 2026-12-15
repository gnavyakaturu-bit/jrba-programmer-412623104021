# Bugs fixed in billing.py

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | round_up_kg | 2.3 kg gives 2 instead of 3 | int() cuts the decimal part (rounds down) | Used math.ceil() | My test expected 3 and failed |
| 2 | chargeable_weight | Returns the lower weight (actual 2 kg, volumetric 4.8 kg gives 2) | min() used instead of max() | Changed to max() | Check-yourself value 5 did not match |
| 3 | parse_amount | "Rs 1,250" raises ValueError (traceback) | The comma was not removed before int() | Added .replace(",", "") | Read the traceback: invalid literal for int() |
| 4 | discount_percent | 5000 gives 0% and 20000 gives 5% | Used > instead of >= (amount itself must be included) | Changed to >= | Boundary test with 4999, 5000, 19999, 20000 |
| 5 | add_line | Second invoice shows lines from the first | Mutable default argument lines=[] is shared between calls | lines=None, then create a new list inside | Test called add_line twice and got 2 lines |
| 6 | invoice_total | First line is missing from the subtotal; empty list gives wrong result | range(1, len(lines)) skips index 0 | Changed to range(len(lines)) | Printed subtotal with the debugger: 2500 instead of 5500 |
