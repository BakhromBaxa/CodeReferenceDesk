---
title: while Statement (C++) | Microsoft Learn
description: 'Learn more about: while Statement (C++)'
canonicalUrl: https://learn.microsoft.com/en-us/cpp/cpp/while-statement-cpp?view=msvc-180
updated_at: 2021-08-03T17:40:00.0000000Z
monikers:
- msvc-140
- msvc-150
- msvc-160
- msvc-170
- msvc-180
platformId: 08dfa424-0b6a-5046-70cc-3501622b8604
---

# while Statement (C++)

Executes *statement* repeatedly until *expression* evaluates to zero.

## Syntax

```
while ( expression )
   statement
```

## Remarks

The test of *expression* takes place before each execution of the loop; therefore, a **`while`** loop executes zero or more times. *expression* must be of an integral type, a pointer type, or a class type with an unambiguous conversion to an integral or pointer type.

A **`while`** loop can also terminate when a [break](break-statement-cpp), [goto](goto-statement-cpp), or [return](return-statement-cpp) within the statement body is executed. Use [continue](continue-statement-cpp) to terminate the current iteration without exiting the **`while`** loop. **`continue`** passes control to the next iteration of the **`while`** loop.

The following code uses a **`while`** loop to trim trailing underscores from a string:

```cpp
// while_statement.cpp

#include <string.h>
#include <stdio.h>
char *trim( char *szSource )
{
    char *pszEOS = 0;

    //  Set pointer to character before terminating NULL
    pszEOS = szSource + strlen( szSource ) - 1;

    //  iterate backwards until non '_' is found
    while( (pszEOS >= szSource) && (*pszEOS == '_') )
        *pszEOS-- = '\0';

    return szSource;
}
int main()
{
    char szbuf[] = "12345_____";

    printf_s("\nBefore trim: %s", szbuf);
    printf_s("\nAfter trim: %s\n", trim(szbuf));
}
```

The termination condition is evaluated at the top of the loop. If there are no trailing underscores, the loop never executes.