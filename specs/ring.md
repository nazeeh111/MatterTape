# Five-lamp ring

Blind contract `2d0109fac65b69e2e014c6eb840592d8e2d7fe83b8803169e4eedf944cf24d49`, file `specs/contract.md`.

Number the lamps 0 through 4. Their colors in order are white, red, blue, green and blue. Start on lamp 0. A moves from lamp r to (2r + 1) mod 5. B moves to (2r + 2) mod 5. Show the current lamp's color before any input and after each symbol through depth 3. The five states s, a, b, c and d represent lamps 0 through 4 in that order.

## Independent answers

List all words by length, and within each length in alphabetical order with A before B. Number the empty word 0 and the remaining words 1 through 14. Repeat the five colors three times down this list. Each word of rank n has children of ranks 2n + 1 and 2n + 2, so reading the rank modulo 5 gives the lamp directly.

I checked the written answers for all 15 words using a whole-word calculation. Prepend a 1 to the bits of the word with A as 0 and B as 1, interpret the result in binary and subtract 1. Index the color sequence by that number modulo 5. Separately, I followed the JSON transitions from the start for every word and compared both results with each written answer. I also checked every transition target and confirmed all five states are reached by depth 2.

## Distinguishing cases

AB is blue and BA is white. AAB, ABA and BAA give green, blue and red with the same symbol counts. B and AB both show blue, yet the same next input A gives white for BA and blue for ABA. Keeping only the visible color would lose information. The empty word and BA return to the same state.
