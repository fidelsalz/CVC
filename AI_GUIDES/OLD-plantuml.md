  Revise all .puml files to comply with 
  PlantUML best practices:

  1. Use package containers for visual 
  grouping - Always wrap related
  components, databases, and other elements
   in package containers instead of
  applying styles directly to individual
  components.
  2. Apply skinparam styling via 
  stereotypes - Define skinparam 
  packageBackgroundColor<<stereotype>> at
  the diagram start for each distinct
  package type, then apply stereotypes to
  packages using <<stereotype>> syntax.
  3. Avoid naming conflicts - When
  components are nested inside packages,
  use distinct alias names for components
  (e.g., FrontendComponent instead of
  Frontend) to prevent "already defined"
  errors from package and component sharing
   the same identifier.
  4. Use appropriate diagram syntax -
  Ensure all syntax matches the diagram
  type:
    - Component diagrams: Use note 
  top/bottom/left/right of [element]
  instead of == separators (which are
  sequence diagram syntax)
    - Avoid sequence diagram markers (==)
  in component/deployment diagrams
    - Don't reference elements inside
  packages from outside without proper
  scoping
  5. Remove dangling references - Delete
  any blocks that try to reference
  components that now live inside packages
  (e.g., cloud blocks referencing packaged
  components).
  6. Validate element references - Ensure
  all relationship arrows (->, -->) use the
   correct alias names that match actual
  component definitions.