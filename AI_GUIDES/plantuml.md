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