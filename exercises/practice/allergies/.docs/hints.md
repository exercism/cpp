# Hints

## Choosing an approach

Every allergen value is a power of 2, so a score is really a row of on/off flags: eggs is the 1s place, peanuts the 2s place, shellfish the 4s place, and so on. Whatever approach you pick has to answer one question for each allergen: *is its flag on in this score?*

Two common ways to ask it:

- **Bit operations.** Combine the score with the allergen's value using a bitwise AND. The result keeps only that allergen's flag, so if you get the allergen's value back, the flag was on.
- **Arithmetic.** Divide the score by the allergen's value to move its flag into the 1s place, then check whether the result is odd or even.

**Worked input: score 34** (peanuts 2 + chocolate 32, which is `100010` in binary).

| Allergen | Bit operations | Arithmetic | Allergic? |
|---|---|---|---|
| peanuts (2) | `34 & 2` gives 2, equal to the value | 34 / 2 = 17, odd | yes |
| eggs (1) | `34 & 1` gives 0, not equal to the value | 34 / 1 = 34, even | no |

**Trade-off.** Bit operations are one step per allergen and are the usual way to work with flags, but they assume you are comfortable with binary. Arithmetic needs no binary knowledge, so it can be easier to follow, at the cost of a division and a remainder per allergen. Neither needs extra memory, and both rely on the values being powers of 2. Both also ignore scores above 128 as long as you only check the eight known allergens. Pick bit operations if you want the idiomatic version, or arithmetic if readability for newcomers matters more.