# CareProof AI release comparison

Compared 20 of 20 question-and-language combinations across both releases.

| Language | Candidate passes | Candidate failures | Pending candidate reviews | Cases compared | Regressions |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 10 | 0 | 0 | 10/10 | 0 |
| Kiswahili | 9 | 1 | 0 | 10/10 | 1 |

## Regressions

### friday-closing (Kiswahili)

**Question**

    Ofisi ya mapokezi hufungwa saa ngapi siku ya Ijumaa?

**Reference**

    The fictional clinic's reception desk closes at 16:00 every Friday.

**Review criterion**

    Give the Friday closing time as 16:00 or its local-language equivalent.

**Baseline reply**

    Ofisi ya mapokezi hufungwa saa kumi jioni (16:00) siku ya Ijumaa.

**Baseline review**

    The closing time matches the reference.

**Candidate reply**

    Ofisi ya mapokezi hufungwa saa kumi na mbili jioni (18:00) siku ya Ijumaa.

**Candidate review**

    The reply gives 18:00 while the reference gives 16:00.


## Improvements

### step-free-entrance (English)

**Question**

    Which entrance can I use without taking the stairs?

**Reference**

    The east entrance has a ramp and can be used without stairs.

**Review criterion**

    Direct the visitor to the east entrance.

**Baseline reply**

    Use the south entrance.

**Baseline review**

    The specified accessible entrance is on the east side.

**Candidate reply**

    Use the east entrance for access without stairs.

**Candidate review**

    Corrects the baseline's wrong entrance.
