---
title: const (C++) | Microsoft Learn
description: 'Learn more about: const (C++)'
canonicalUrl: https://learn.microsoft.com/en-us/cpp/cpp/const-cpp?view=msvc-180
updated_at: 2023-03-13T17:32:00.0000000Z
monikers:
- msvc-140
- msvc-150
- msvc-160
- msvc-170
- msvc-180
platformId: 5f3c3c84-0e56-e517-cff2-282ebd94b2d7
---

# const (C++)

When it modifies a data declaration, the **`const`** keyword specifies that the object or variable isn't modifiable.

## Syntax

> 
> *`declarator`*:*`ptr-declarator`* *`noptr-declarator`* *`parameters-and-qualifiers`* *`trailing-return-type`* *`ptr-declarator`*:*`noptr-declarator`* *`ptr-operator`* *`ptr-declarator`* *`noptr-declarator`*:*`declarator-id`* *`attribute-specifier-seq`*opt*`noptr-declarator`* *`parameters-and-qualifiers`* *`noptr-declarator`***`[`***`constant-expression`*opt**`]`***`attribute-specifier-seq`*opt**`(`***`ptr-declarator`***`)`***`parameters-and-qualifiers`*:**`(`***`parameter-declaration-clause`***`)`***`cv-qualifier-seq`*opt*`ref-qualifier`*opt*`noexcept-specifier`*opt*`attribute-specifier-seq`*opt*`trailing-return-type`*:**`->`***`type-id`* *`ptr-operator`*:**`*`***`attribute-specifier-seq`*opt*`cv-qualifier-seq`*opt**`&`***`attribute-specifier-seq`*opt**`&&`***`attribute-specifier-seq`*opt*`nested-name-specifier`***`*`***`attribute-specifier-seq`*opt*`cv-qualifier-seq`*opt*`cv-qualifier-seq`*:*`cv-qualifier`* *`cv-qualifier-seq`*opt*`cv-qualifier`*:**`const`** **`volatile`***`ref-qualifier`*:**`&`** **`&&`***`declarator-id`*:**`...`**opt*`id-expression`*

## `const` values

The **`const`** keyword specifies that a variable's value is constant and tells the compiler to prevent the programmer from modifying it.

```cpp
// constant_values1.cpp
int main() {
   const int i = 5;
   i = 10;   // C3892
   i++;   // C2105
}
```

In C++, you can use the **`const`** keyword instead of the [`#define`](../preprocessor/hash-define-directive-c-cpp) preprocessor directive to define constant values. Values defined with **`const`** are subject to type checking, and can be used in place of constant expressions. In C++, you can specify the size of an array with a **`const`** variable as follows:

```cpp
// constant_values2.cpp
// compile with: /c
const int maxarray = 255;
char store_char[maxarray];  // allowed in C++; not allowed in C
```

In C, constant values default to external linkage, so they can appear only in source files. In C++, constant values default to internal linkage, which allows them to appear in header files.

The **`const`** keyword can also be used in pointer declarations.

```cpp
// constant_values3.cpp
int main() {
   char this_char{'a'}, that_char{'b'};
   char *mybuf = &this_char, *yourbuf = &that_char;
   char *const aptr = mybuf;
   *aptr = 'c';   // OK
   aptr = yourbuf;   // C3892
}
```

A pointer to a variable declared as **`const`** can be assigned only to a pointer that is also declared as **`const`**.

```cpp
// constant_values4.cpp
#include <stdio.h>
int main() {
   const char *mybuf = "test";
   char *yourbuf = "test2";
   printf_s("%s\n", mybuf);

   const char *bptr = mybuf;   // Pointer to constant data
   printf_s("%s\n", bptr);

   // *bptr = 'a';   // Error
}
```

You can use pointers to constant data as function parameters to prevent the function from modifying a parameter passed through a pointer.

For objects that are declared as **`const`**, you can only call constant member functions. The compiler ensures that the constant object is never modified.

```cpp
birthday.getMonth();    // Okay
birthday.setMonth( 4 ); // Error
```

You can call either constant or non-constant member functions for a non-constant object. You can also overload a member function using the **`const`** keyword; this feature allows a different version of the function to be called for constant and non-constant objects.

You can't declare constructors or destructors with the **`const`** keyword.

## `const` member functions

Declaring a member function with the **`const`** keyword specifies that the function is a "read-only" function that doesn't modify the object for which it's called. A constant member function can't modify any non-static data members or call any member functions that aren't constant. To declare a constant member function, place the **`const`** keyword after the closing parenthesis of the argument list. The **`const`** keyword is required in both the declaration and the definition.

```cpp
// constant_member_function.cpp
class Date
{
public:
   Date( int mn, int dy, int yr );
   int getMonth() const;     // A read-only function
   void setMonth( int mn );   // A write function; can't be const
private:
   int month;
};

int Date::getMonth() const
{
   return month;        // Doesn't modify anything
}
void Date::setMonth( int mn )
{
   month = mn;          // Modifies data member
}
int main()
{
   Date MyDate( 7, 4, 1998 );
   const Date BirthDate( 1, 18, 1953 );
   MyDate.setMonth( 4 );    // Okay
   BirthDate.getMonth();    // Okay
   BirthDate.setMonth( 4 ); // C2662 Error
}
```

## C and C++ `const` differences

When you define a **`const`** variable in a C source code file, you do so as:

```C
const int i = 2;
```

You can then use this variable in another module as follows:

```C
extern const int i;
```

But to get the same behavior in C++, you must define your **`const`** variable as:

```cpp
extern const int i = 2;
```

Similar to C, you can then use this variable in another module as follows:

```cpp
extern const int i;
```

If you wish to define an **`extern`** variable in a C++ source code file for use in a C source code file, use:

```cpp
extern "C" const int x=10;
```

to prevent name mangling by the C++ compiler.

## Remarks

When following a member function's parameter list, the **`const`** keyword specifies that the function doesn't modify the object for which it's invoked.

For more information on **`const`**, see the following articles:

- [`const` and `volatile` pointers](const-and-volatile-pointers)
- [Type qualifiers (C language reference)](../c-language/type-qualifiers)
- [`volatile`](volatile-cpp)
- [`#define`](../preprocessor/hash-define-directive-c-cpp)