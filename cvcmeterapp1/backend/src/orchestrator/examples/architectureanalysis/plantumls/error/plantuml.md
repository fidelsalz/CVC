## PlantUML Best Practices Checklist

### 1. Use Packages for Logical Grouping
- Wrap all related components, databases, and interfaces in `package` containers
- Group by architectural layers, modules, or functional domains
- Do NOT apply styles directly to individual elements; use packages instead
- Example:
  ```
  package "Adapters Layer" <<adapter>> {
    component [ComponentName] as ComponentAlias
  }
  ```

### 2. Define Stereotype Styling at Diagram Start
- Define all `skinparam` rules at the beginning of the diagram
- Use distinct stereotypes for each package type (e.g., `<<external>>`, `<<adapter>>`, `<<port>>`, `<<core>>`)
- Apply stereotype styling pattern: `skinparam packageBackgroundColor<<stereotype>> #COLOR`
- Then assign stereotypes to packages: `package "Name" <<stereotype>> { ... }`
- Example:
  ```
  skinparam packageBackgroundColor<<adapter>> #E6F3FF
  package "Adapters Layer" <<adapter>> { ... }
  ```

### 3. Use Distinct Alias Names for All Elements
- When nesting elements inside packages, use unique alias names (not the same as the package name)
- Prevent "already defined" errors by using descriptive aliases
- Pattern: `component [Display Name] as UniqueAlias`
- Example: `component [ArrayMeterReadingAdapter] as AdapterComponent` (not just `ArrayMeterReadingAdapter`)

### 4. Match Diagram Type Syntax
- **For Component Diagrams**:
  - Use `component`, `interface`, `note top/bottom/left/right of [alias]`
  - Avoid sequence diagram markers (`==` blocks)
  - Use proper relationship syntax: `-->`, `.|>`, etc.
- **For Class Diagrams**:
  - Use `class`, `interface`, show methods/fields
  - Avoid mixing with component syntax
- **General Rule**: Don't mix syntax types in one diagram

### 5. Use Proper Element Scoping
- Always reference elements by their alias names (not display names)
- When referencing elements inside packages, use the alias defined within the package
- Pattern: `AliasA --> AliasB` (matches the `as AliasName` definitions)
- Example:
  ```
  component [Data Source] as DataAlias
  component [Processor] as ProcessAlias
  DataAlias --> ProcessAlias
  ```

### 6. Validate All References
- Before finalizing, verify:
  - All relationship arrows (`-->`, `.|>`, etc.) use correct alias names
  - No references to undefined or misnamed elements
  - All aliases in relationships match their `as AliasName` definitions
  - No orphaned/dangling references
- Use a PlantUML validator or renderer to catch errors early

---

## 7. Arrow and Relationship Syntax Reference

### Valid Arrow Types
- `-->` : Solid arrow (most common dependency)
- `.|>` : Realization/Implementation arrow (interface implementation)
- `-.->` : Dotted arrow (optional/future dependency)
- `..>` : Dotted arrow alternative
- `<--` : Reverse arrow (rarely used)
- `<|..` : Reverse realization arrow
- `:` or `: label` : Add relationship labels

### Valid Examples
```puml
' Dependency relationship
adapterCSV --> portPower

' Implementation relationship (for interfaces)
adapterCSV .|> portPower : implements

' Dotted optional relationship with label
orchDI -.-> hexHandler : provides

' Relationship with descriptive label
csvAdapter --> model : uses
```

### INVALID Arrow Syntax (❌ Common Mistakes)
- `-.implements.->` ❌ Invalid syntax - use `.|>` instead
- `-.provides.->` ❌ Invalid syntax - use `-.->` instead
- `-|>` ❌ Wrong realization syntax - use `.|>` instead
- `-> : label` ❌ Wrong label placement - use `-> : label` with space before colon

---

## 8. Diagram-Type Specific Syntax Guide

### Component Diagram Elements
```puml
@startuml component_example
component "Component Name" as componentAlias
interface "Interface Name" as interfaceAlias
note top of componentAlias
  This is a note
end note

' Relationships
componentAlias --> interfaceAlias
componentAlias .|> interfaceAlias : implements
@enduml
```

### Package Diagram Elements
```puml
@startuml package_example
package "Package Name" {
    component "File/Element" as fileAlias
}

package "Nested Structure" {
    rectangle "Sub-package" {
        component "Element" as elem
    }
}

' Relationships use aliases
fileAlias --> elem
@enduml
```

### Class Diagram Elements
```puml
@startuml class_example
class ClassName {
    -field: type
    +method(): void
}

interface InterfaceName {
    {abstract} abstractMethod()
}

' Inheritance
ClassName <|-- SubClass
ClassName .|> InterfaceName : implements
@enduml
```

### Data Flow Diagram Elements
```puml
@startuml dataflow_example
actor "User" as user
process "(Process Name)" as process1
database "Database" as db
datastore "Data Store" as store
cloud "External System" as cloud1

user -> process1 : data
process1 -> db : save
@enduml
```

### Timing Diagram Elements
```puml
@startuml timing_example
robust "Participant Name" as participant1
participant1 is idle
participant1 -> participant1 : action()
participant1 is active
@enduml
```

---

## 9. Stereotype Nesting Gotchas

### ❌ WRONG: Stereotypes on Nested Packages
```puml
package "Top Level" <<layer>> {
    package "Nested" <<layer>> {  ' ❌ Can't apply stereotype to nested package
        component "Element" as elem
    }
}
```

### ✅ CORRECT: Only Top-Level Stereotypes
```puml
package "Top Level" <<layer>> {
    rectangle "Nested Container" {  ' Use rectangle or plain package instead
        component "Element" as elem
    }
}
```

### ✅ ALSO CORRECT: Define Styles at Top Level
```puml
skinparam packageBackgroundColor<<layer>> #E6F3FF
skinparam packageBorderColor<<layer>> #0066CC

package "Styled Package" <<layer>> {
    rectangle "Nested" {
        component "Element" as elem
    }
}
```

---

## 10. Common Mistakes and Fixes

### Mistake 1: Invalid Component Syntax in Different Diagram Types
**❌ Wrong:**
```puml
component [Component Name] as alias  ' Wrong - bracket syntax not standard
component "Component Name"            ' Missing alias
```

**✅ Correct:**
```puml
component "Component Name" as alias
component [Component Name] as alias
```

### Mistake 2: Invalid File Element Syntax
**❌ Wrong:**
```puml
file [filename.py] as file1           ' Wrong bracket syntax
file "filename.py"                    ' Missing alias
```

**✅ Correct:**
```puml
component "filename.py" as filealias
[filename.py] as filealias
```

### Mistake 3: Using Display Names Instead of Aliases in Relationships
**❌ Wrong:**
```puml
component [CSV Adapter] as csvAdapter
component [Port] as portAlias

[CSV Adapter] --> [Port]  ' ❌ Using display names, not aliases
```

**✅ Correct:**
```puml
component [CSV Adapter] as csvAdapter
component [Port] as portAlias

csvAdapter --> portAlias  ' ✅ Using aliases
```

### Mistake 4: Invalid Relationship Arrow Syntax
**❌ Wrong:**
```puml
adapter -.implements.-> port  ' Invalid syntax
adapter -.provides.-> handler ' Invalid syntax
```

**✅ Correct:**
```puml
adapter .|> port : implements
adapter -.-> handler : provides
```

### Mistake 5: Mixing Diagram Syntax Types
**❌ Wrong:**
```puml
@startuml component_diagram
class ClassName {         ' ❌ Class syntax in component diagram
    field: type
}
component [Component] as comp
@enduml
```

**✅ Correct:**
```puml
@startuml component_diagram
component "Component Type" as comp
interface "Interface Type" as iface
comp .|> iface
@enduml
```

---

## 11. Enhanced Element Scoping Examples

### Example 1: Simple Package with Components
```puml
package "Adapters" {
    component "CSV Adapter" as csvAdapter
    component "REST Adapter" as restAdapter
}

package "Ports" {
    interface "Input Port" as inputPort
}

' ✅ Correct: Reference by alias, not display name
csvAdapter .|> inputPort
restAdapter .|> inputPort
```

**Rules Applied:**
- Each element has unique alias (`csvAdapter`, `restAdapter`, `inputPort`)
- Relationships reference aliases, not display names
- Aliases are descriptive and follow naming pattern (lowercase + suffix)

### Example 2: Nested Packages with Consistent Aliases
```puml
package "Orchestrator" {
    package "Examples" {
        component "Import Script" as importScript
    }

    rectangle "Core" {
        component "Composition Root" as compRoot
    }
}

package "Handlers" {
    component "Power Reading Handler" as prHandler
}

' ✅ Correct: All relationships use aliases
importScript --> compRoot
compRoot --> prHandler
```

**Rules Applied:**
- Nested elements still use unique aliases
- Relationships access elements by their alias
- Mix of package and rectangle for visual hierarchy

### Example 3: Multiple References with Same Alias
```puml
package "Layer A" {
    component "Service" as serviceA
}

package "Layer B" {
    component "Service" as serviceB
}

package "Layer C" {
    component "Controller" as controller
}

' ✅ Correct: Aliases are unique even though display names are similar
controller --> serviceA
controller --> serviceB
serviceA --> serviceB
```

**Rules Applied:**
- Aliases are unique even when display names are similar
- Different packages can have similar component names with different aliases
- Clear alias naming convention (serviceA vs serviceB)

---

## 12. Validation Best Practices

### Online PlantUML Validator
1. Visit: https://www.plantuml.com/plantuml/uml/
2. Copy your complete `.puml` file content
3. Paste into the editor
4. Observe rendering - diagrams should appear without errors

### What to Look For When Validating
- ✅ All elements are rendered
- ✅ All relationships/arrows are visible
- ✅ Colors and styling are applied
- ✅ Text is readable and properly positioned
- ❌ No error messages in editor
- ❌ No missing elements or "undefined" warnings

### Common PlantUML Error Messages
| Error | Cause | Fix |
|-------|-------|-----|
| `Error line X: Syntax Error` | Invalid syntax at that line | Check arrow type or element syntax |
| `Error: Unknown element` | Element not defined or wrong alias | Verify alias matches definition |
| `Error: Duplicate element` | Same alias used twice | Rename one with unique alias |
| `Error: Unknown diagram type` | Invalid `@startuml type` | Use valid type: component, class, sequence, etc. |

### Debug Checklist
- [ ] All `@startuml` / `@enduml` are paired
- [ ] All opening braces `{` have closing `}`
- [ ] All aliases in relationships match definitions
- [ ] All `package`, `component`, `class` etc. have display names
- [ ] All aliases are unique (no duplicates)
- [ ] Arrow syntax is valid (`-->`, `.|>`, `-.->`, not `-.x.->`)
- [ ] Stereotype syntax is correct (only top-level packages)

---

## 13. Color and Styling Reference Guide

### Color Naming Conventions
- Use hex colors for consistency: `#E6F3FF` (light blue)
- Common color palette:
  - Reds: `#FFE6E6` (light), `#CC0000` (dark)
  - Blues: `#E6F3FF` (light), `#0066CC` (dark)
  - Oranges: `#FFF4E6` (light), `#FF9900` (dark)
  - Greens: `#E6FFE6` (light), `#00CC00` (dark)
  - Purples: `#F0E6FF` (light), `#6600CC` (dark)

### Architecture Layer Color Scheme
```puml
' External Systems - Red (outside, untrusted)
skinparam packageBackgroundColor<<external>> #FFE6E6
skinparam packageBorderColor<<external>> #CC0000

' Adapters - Blue (input/output adapters)
skinparam packageBackgroundColor<<adapter>> #E6F3FF
skinparam packageBorderColor<<adapter>> #0066CC

' Ports/Interfaces - Orange (interaction points)
skinparam packageBackgroundColor<<port>> #FFF4E6
skinparam packageBorderColor<<port>> #FF9900

' Core/Hexagon - Green (business logic)
skinparam packageBackgroundColor<<hexagon>> #E6FFE6
skinparam packageBorderColor<<hexagon>> #00CC00

' Infrastructure - Purple (supporting services)
skinparam packageBackgroundColor<<infra>> #F0E6FF
skinparam packageBorderColor<<infra>> #6600CC
```

### When to Use Different Colors
| Layer | Color | Purpose |
|-------|-------|---------|
| **External Systems** | Red | Warning: external/untrusted |
| **Adapters** | Blue | Technical implementation details |
| **Ports** | Orange | Connection points and contracts |
| **Core Logic** | Green | Business value, protected |
| **Infrastructure** | Purple | Supporting utilities |

### Styling Different Element Types
```puml
' For robustness diagrams
skinparam boundaryBackgroundColor #E6F3FF
skinparam boundaryBorderColor #0066CC
skinparam controlBackgroundColor #FFF4E6
skinparam controlBorderColor #FF9900
skinparam entityBackgroundColor #E6FFE6
skinparam entityBorderColor #00CC00

' For data flow diagrams
skinparam actorBackgroundColor #E6F3FF
skinparam databaseBackgroundColor #FFF4E6
skinparam databaseBorderColor #FF9900
```

---

## 14. Quick Reference Cheat Sheet

### Diagram Type Keywords
| Diagram | Keyword | Elements |
|---------|---------|----------|
| Component | `component`, `interface`, `package` | Dependencies, interfaces |
| Class | `class`, `interface` | Inheritance, associations |
| Sequence | `participant`, `actor` | Message flows, interactions |
| Package | `package`, `rectangle` | Module structure |
| Data Flow | `actor`, `process`, `database` | Data transformations |
| Timing | `robust`, `participant` | State changes, timing |

### Element Definition Patterns
```puml
' Component with alias
component "Display Name" as aliasName

' Package with stereotype
package "Package Name" <<stereotype>> { ... }

' Relationship with label
aliasA --> aliasB : relationship label

' Implementation/Realization
implementer .|> interface : implements

' Optional/Dotted relationship
provider -.-> consumer : provides
```

### Common Skinparam Rules
```puml
' Background and borders
skinparam packageBackgroundColor<<stereotype>> #COLOR
skinparam packageBorderColor<<stereotype>> #COLOR

' Text styling
skinparam packageFontSize 14
skinparam packageFontColor #333333

' Diagram-wide settings
skinparam backgroundColor #F5F5F5
!theme plain
```

### Valid Arrow Syntax Quick Reference
```
-->      ' Solid arrow (dependency)
.|>      ' Realization/Implementation
-.->     ' Dotted optional dependency
<--      ' Reverse direction
--       ' Just line, no arrow
```

---

## 15. Cross-References to Real Project Examples

### Canonical Example: hexagonal_architecture_overview.puml
Location: `/error/01_hexagonal_architecture_overview.puml`

**What it demonstrates:**
- ✅ Proper package grouping with stereotypes (lines 17-58)
- ✅ Multiple stereotype definitions (lines 6-15)
- ✅ Correct component syntax and aliases (lines 18-52)
- ✅ Valid relationship arrows (lines 60-82)
- ✅ Mixed arrow types: `-->`, `.|>`, `-.->` (lines 64-67)

**Best practices shown:**
- Clear naming convention for aliases: `ext*`, `adapter*`, `port*`, `hex*`
- Grouped related components in packages
- Professional color scheme with 5 distinct layers
- Comprehensive relationship documentation

### Complete Module Structure Example: package_diagram_module_structure.puml
Location: `/error/05_package_diagram_module_structure.puml`

**What it demonstrates:**
- ✅ Nested package hierarchy
- ✅ Proper file/component element aliases
- ✅ File naming patterns preserved in display names
- ✅ Accurate dependency relationships

### Traceability Example: matrix_diagram_traceability.puml
Location: `/error/15_matrix_diagram_traceability.puml`

**What it demonstrates:**
- ✅ Organized package structure
- ✅ Clear architectural layer separation
- ✅ Proper implementation arrow syntax
- ✅ Readable relationship labels

---

## 16. Troubleshooting FAQ

### Q: "Why doesn't my diagram render?"
**A: Check these items in order:**
1. Is it wrapped in `@startuml` / `@enduml`?
2. Are all braces `{` and `}` paired?
3. Are all strings quoted properly?
4. Are all aliases in relationships defined?
5. Are arrow types valid (`-->`, `.|>`, not `-.x.->`)?
6. Is the diagram type correct (component, class, sequence)?

### Q: "I get 'undefined reference' error - how do I fix it?"
**A: This means an alias in a relationship doesn't exist:**
```puml
' ❌ Problem:
component [Adapter] as adapter
handler --> adapter  ' 'handler' not defined!

' ✅ Solution:
component [Adapter] as adapter
component [Handler] as handler
handler --> adapter  ' Both defined
```

### Q: "Can I apply stereotypes to nested packages?"
**A: No.** Stereotypes only work on top-level packages:
```puml
' ❌ Wrong:
package "Outer" <<style>> {
    package "Inner" <<style>> { ... }  ' ❌ Can't style inner
}

' ✅ Right:
package "Outer" <<style>> {
    rectangle "Inner" { ... }  ' Use rectangle for nesting
}
```

### Q: "How do I choose between component, class, or package diagram?"
**A: Ask yourself:**
- Want to show **architecture layers**? → Component diagram
- Want to show **class inheritance & methods**? → Class diagram
- Want to show **module/file structure**? → Package diagram
- Want to show **data transformations**? → Data Flow diagram
- Want to show **timing/sequences**? → Timing/Sequence diagram

### Q: "My relationship arrows aren't showing - why?"
**A: Common causes:**
1. Arrow syntax invalid (check for typos in `-->`, `.|>`)
2. Alias names don't match definition
3. Elements are in different contexts (nested in different packages)
4. Using display names instead of aliases

### Q: "Can I use spaces or special characters in aliases?"
**A: No.** Aliases must be valid identifiers:
```puml
' ❌ Wrong:
component [Name] as my adapter     ' Space in alias
component [Name] as adapter-main   ' Hyphen not allowed

' ✅ Right:
component [Name] as myAdapter      ' camelCase
component [Name] as adapter_main   ' snake_case
component [Name] as AdapterMain    ' PascalCase
```

### Q: "How do I add comments to my PlantUML files?"
**A: Use single quotes:**
```puml
' This is a comment
' Every line needs a single quote

package "Adapters" {
    ' Comments work here too
    component [Adapter] as adapter
}
```

### Q: "Can I validate my `.puml` file locally?"
**A: Yes, several options:**
1. **Online Editor:** https://www.plantuml.com/plantuml/uml/
2. **CLI Tool:** `plantuml filename.puml` (requires installation)
3. **VS Code Extension:** "PlantUML" extension (auto-renders in sidebar)
4. **GitHub:** Include `.puml` in repo - GitHub will render inline