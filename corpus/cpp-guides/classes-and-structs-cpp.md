---
title: Classes and Structs (C++) | Microsoft Learn
description: 'Learn more about: Classes and Structs (C++)'
canonicalUrl: https://learn.microsoft.com/en-us/cpp/cpp/classes-and-structs-cpp?view=msvc-180
updated_at: 2021-08-03T17:40:00.0000000Z
monikers:
- msvc-140
- msvc-150
- msvc-160
- msvc-170
- msvc-180
platformId: 37146d69-c696-c64f-bc39-ae8cf3c4251c
---

# Classes and Structs (C++)

This section introduces C++ classes and structs. The two constructs are identical in C++ except that in structs the default accessibility is public, whereas in classes the default is private.

Classes and structs are the constructs whereby you define your own types. Classes and structs can both contain data members and member functions, which enable you to describe the type's state and behavior.

The following topics are included:

- [class](class-cpp)
- [struct](struct-cpp)
- [Class Member Overview](class-member-overview)
- [Member Access Control](member-access-control-cpp)
- [Inheritance](inheritance-cpp)
- [Static Members](static-members-cpp)
- [User-Defined Type Conversions](user-defined-type-conversions-cpp)
- [Mutable Data Members (mutable specifier)](mutable-data-members-cpp)
- [Nested Class Declarations](nested-class-declarations)
- [Anonymous Class Types](anonymous-class-types)
- [Pointers to Members](pointers-to-members)
- [this Pointer](this-pointer)
- [C++ Bit Fields](cpp-bit-fields)

The three class types are structure, class, and union. They are declared using the [struct](struct-cpp), [class](class-cpp), and [union](unions) keywords. The following table shows the differences among the three class types.

For more information on unions, see [Unions](unions). For information on classes and structs in C++/CLI and C++/CX, see [Classes and Structs](../extensions/classes-and-structs-cpp-component-extensions).

### Access Control and Constraints of Structures, Classes and Unions

| Structures | Classes | Unions |
| --- | --- | --- |
| class key is **`struct`** | class key is **`class`** | class key is **`union`** |
| Default access is public | Default access is private | Default access is public |
| No usage constraints | No usage constraints | Use only one member at a time |