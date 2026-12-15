# Watch as a stranger

Read review.json. Each frame has an exact time in seconds. Change is the fraction of pixels that changed significantly. A box is a candidate crop in measurement coordinates. Findings are automatic intervals. Missing audio or text is normal.

Inspect every sheet in time order, full resolution. Compare successive frames. Track what the pointer and highlighted control actually do against timed speech. Distinguish a held result from waiting for a result. Look for long waits, legibility on a phone, confusing claims, missed actions and audio risks. Use measured levels as evidence of a potential mix issue, never proof of what a listener heard. Without text, skip speech claims.

Write notes.json as one UTF-8 JSON array. Each object has:

- kind — "pick" or "problem"
- at — number, exact frame time in review.json (problems can also use a finding start)
- evidence — observable change, specific quoted label, value, pointer location or timed sound with at least two distinctive words or values, 16–360 characters
- reason — why a newcomer cares, or what confused them and how to fix it, up to 360 characters
- picks require caption — short, readable sound-off copy describing this outcome, up to 52 characters. Set transition to true to veto zoom for a broad transition.
- problems can include end in seconds when you can bound the dead time.

Pick the earliest frame revealing each distinct important result. Favor a complete mini-story in 3–6 beats when justified. Skip repeats, spinners, loading and dead air. For a tool walkthrough include how to start it. Don't invent problems to hit a quota. Cite the first frame where each issue is visible. Describe tiny type by location if illegible. Don't duplicate automatic findings unless the screen or speech adds context. Never supply coordinates.

Before saving, delete unsupported observations and check timestamps against review.json. If there's nothing to substantiate, write [].

Use a high bar for problems. Keep up to four distinct obstacles with direct evidence. A readable result held on screen, a hovering pointer, or an unused next action is normal. Sparse sampling can miss clicks. Avoid inferring that a step was skipped. Omit pacing preferences and speculative improvements. Flag a wait when the video visibly stalls or the interface is busy. For readability, identify specific content that collapses at viewing size. Combine repeated instances of a single issue. A coherent walkthrough can have zero problems.

Include an exact double-quoted label, number, color, spatial detail, concrete interface element or audio cue in every evidence field. The validator screens for these anchors.
