---
title: <filesystem> | Microsoft Learn
description: Describes the classes, functions, and types in the filesystem header of the Standard C++ library.
canonicalUrl: https://learn.microsoft.com/en-us/cpp/standard-library/filesystem?view=msvc-180
updated_at: 2026-08-31T17:35:00.0000000Z
monikers:
- msvc-140
- msvc-150
- msvc-160
- msvc-170
- msvc-180
platformId: c8e1d817-abb2-0e5a-8111-7596aebdef5a
---

# <filesystem>

For current code, include the C++17 standard header `<filesystem>` and use the `std::filesystem` namespace for classes and functions that manipulate and retrieve information about paths, files, and directories. Compile with `/std:c++17` or later.

## Syntax

```cpp
#include <filesystem> // C++17 standard header file name
using namespace std::filesystem;
```

Note

Historical note: Before C++17 standardized `<filesystem>`, MSVC shipped a separate prestandard implementation in the `<experimental/filesystem>` header, which was removed starting in MSVC Build Tools version 14.51. For its documentation, see [`<experimental/filesystem>`](experimental-filesystem).

The `<filesystem>` header supports file systems for Microsoft Windows and POSIX.

While most functionality is common to both operating systems, this document identifies where differences occur. For example:

- Windows supports multiple root names, such as `c:` or `\\network_name`. A file system consists of a forest of trees, each with its own root directory, such as `c:\` or `\\network_name\`, and each with its own current directory, for completing a relative pathname (one that's not an absolute pathname).
- POSIX supports a single tree, with no root name, the single root directory `/`, and a single current directory.

Another significant difference is the native representation of pathnames:

- Windows uses a null-terminated sequence of **`wchar_t`**, encoded as UTF-16 (one or more elements for each character).
- POSIX uses a null-terminated sequence of **`char`**, encoded as UTF-8 (one or more elements for each character).
- An object of class `path` stores the pathname in native form, but supports easy conversion between this stored form and several external forms:

    - A null-terminated sequence of **`char`**, encoded as favored by the operating system.
    - A null-terminated sequence of **`char`**, encoded as UTF-8.
    - A null-terminated sequence of **`wchar_t`**, encoded as favored by the operating system.
    - A null-terminated sequence of **`char16_t`**, encoded as UTF-16.
    - A null-terminated sequence of **`char32_t`**, encoded as UTF-32.

    Interconversions between these representations are mediated, as needed, by the use of one or more `codecvt` facets. If no specific locale object is specified, these facets are obtained from the global locale.

Another difference is the detail with which each operating system lets you specify file or directory access permissions:

- Windows records whether a file is read-only or writable, an attribute that has no meaning for directories.
- POSIX records whether a file can be read, written, or executed (scanned, if a directory). And, whether each operation is allowed for the owner, the owner's group, or for everybody, plus a few other permissions.

Common to both systems is the structure imposed on a pathname once you get past the root name. For the pathname `c:/abc/xyz/def.ext`:

- The root name is `c:`.
- The root directory is `/`.
- The root path is `c:/`.
- The relative path is `abc/xyz/def.ext`.
- The parent path is `c:/abc/xyz`.
- The filename is `def.ext`.
- The stem is `def`.
- The extension is `.ext`.

A minor difference is the preferred separator between the sequence of directories in a pathname. Both operating systems let you write a forward slash `/`, but in some contexts Windows prefers a backslash `\`. The implementation stores its preferred separator in the data member `preferred_separator` in `path`.

Finally, `path` objects have an important feature: You can use them wherever a filename argument is required in the classes defined in the header [`<fstream>`](fstream).

For more information and code examples, see [File system navigation (C++)](file-system-navigation).

## Classes

| Name | Description |
| --- | --- |
| [`directory_entry` class](directory-entry-class) | Describes an object that is returned by a `directory_iterator` or a `recursive_directory_iterator` and contains a `path`. |
| [`directory_iterator` class](directory-iterator-class) | Describes an input iterator that sequences through the file names in a file-system directory. |
| [`filesystem_error` class](filesystem-error-class) | A base class for exceptions that are thrown to report a low-level system error. |
| [`path` class](path-class) | Defines a class that stores an object of template type `String` that is suitable for use as a file name. |
| [`recursive_directory_iterator` class](recursive-directory-iterator-class) | Describes an input iterator that sequences through the file names in a file-system directory. The iterator can also descend into subdirectories. |
| [`file_status` class](file-status-class) | Wraps a `file_type`. |

## Structs

| Name | Description |
| --- | --- |
| [`space_info` structure](space-info-structure) | Holds information about a volume. |

## Functions

[`<filesystem>` functions](filesystem-functions)

## Operators

[`<filesystem>` operators](filesystem-operators)

## Enumerations

| Name | Description |
| --- | --- |
| [`copy_options`](filesystem-enumerations#copy_options) | An enumeration that is used with [copy_file](filesystem-functions#copy_file) and determines behavior if a destination file already exists. |
| [`directory_options`](filesystem-enumerations#directory_options) | An enumeration that specifies options for directory iterators. |
| [`file_type`](filesystem-enumerations#file_type) | An enumeration for file types. |
| [`perm_options`](filesystem-enumerations#perm_options) | Enumerates options for the `permissions` function. |
| [`perms`](filesystem-enumerations#perms) | A bitmask type used to convey permissions and options to permissions |