# 🎯 Frontend Development Guidelines for Claude Code

## Core Principles

1. **ALWAYS use existing shadcn-svelte components first**
2. **If it doesn't exist in shadcn → Create a reusable component FIRST, then use it**
3. **Never write one-off UI code inline**

---

## Before Writing ANY UI Code

### 1. Check what's installed

```bash
ls src/lib/components/ui/
```

### 2. Check shadcn-svelte registry

- Available components: https://www.shadcn-svelte.com/docs/components
- If component exists → use it
- If not → Check if we can add it via CLI

### 3. Add missing shadcn components

```bash
npx shadcn-svelte@latest add [component-name]
# Example: npx shadcn-svelte@latest add button dialog table
```

---

## 🚨 Component Creation Rule (CRITICAL)

**Never write UI code directly in pages/routes!**

### If shadcn doesn't have it:

1. **Create the component file FIRST** in `src/lib/components/custom/`
2. **Make it reusable** with proper props and TypeScript
3. **THEN import and use it** in your page/route

---

## ✅ CORRECT Flow Example

### Step 1: Create the Component

```svelte
<!-- src/lib/components/custom/StatusIndicator.svelte -->
<script lang="ts">
  import { Badge } from "$lib/components/ui/badge";
  
  export let status: 'active' | 'inactive' | 'error';
  export let label: string;
</script>

<div class="flex items-center gap-2">
  <Badge variant={status === 'active' ? 'default' : 'destructive'}>
    {status}
  </Badge>
  <span>{label}</span>
</div>
```

### Step 2: Use it in Your Route

```svelte
<!-- src/routes/dashboard/+page.svelte -->
<script lang="ts">
  import StatusIndicator from "$lib/components/custom/StatusIndicator.svelte";
</script>

<StatusIndicator status="active" label="Machine A" />
<StatusIndicator status="error" label="Machine B" />
```

---

## ❌ WRONG (Don't Do This)

```svelte
<!-- src/routes/dashboard/+page.svelte -->
<!-- DON'T write UI code directly inline -->
<div class="flex items-center gap-2">
  <Badge variant="default">active</Badge>
  <span>Machine A</span>
</div>
```

---

## Decision Tree

```
Need UI element?
  ├─ Does shadcn have it?
  │   ├─ Yes → Use shadcn component
  │   └─ No → Can we add it via CLI?
  │       ├─ Yes → Add it: npx shadcn-svelte add [name]
  │       └─ No → Is it reusable/will be used multiple times?
  │           ├─ Yes (or maybe) → CREATE COMPONENT FIRST
  │           │   1. Create in src/lib/components/custom/ComponentName.svelte
  │           │   2. Add props, types, styling
  │           │   3. Then import and use
  │           └─ No (truly one-off) → Still create component for consistency
```

---

## File Organization

```
src/lib/components/
  ui/              # shadcn components (from CLI - don't modify unless customizing)
    button/
    card/
    dialog/
    input/
    ...
  custom/          # Your components (CREATE THESE FIRST)
    StatusIndicator.svelte
    IndustrialGauge.svelte
    MachinePanel.svelte
    DataVisualization.svelte
    ...
```

---

## Component Creation Checklist

When creating a new component:

- [ ] File in `src/lib/components/custom/`
- [ ] Use PascalCase naming (e.g., `MachinePanel.svelte`)
- [ ] Export props with TypeScript types
- [ ] Compose from shadcn components when possible
- [ ] Use Tailwind for styling (match shadcn patterns)
- [ ] Make it reusable (think about props)
- [ ] THEN use it in routes/pages

---

## Complete Example Workflow

### Scenario: Need a machine status panel

#### Step 1: Check if shadcn has it
- No generic "machine panel" in shadcn

#### Step 2: Can we add it via CLI?
- No, it's domain-specific

#### Step 3: CREATE THE COMPONENT FIRST

```svelte
<!-- src/lib/components/custom/MachinePanel.svelte -->
<script lang="ts">
  import { Card } from "$lib/components/ui/card";
  import { Badge } from "$lib/components/ui/badge";
  import { Button } from "$lib/components/ui/button";
  
  export let machineName: string;
  export let status: 'running' | 'stopped' | 'error';
  export let temperature: number;
  export let onStart: () => void;
  export let onStop: () => void;
</script>

<Card.Root>
  <Card.Header>
    <Card.Title>{machineName}</Card.Title>
    <Badge variant={status === 'running' ? 'default' : 'destructive'}>
      {status}
    </Badge>
  </Card.Header>
  <Card.Content>
    <p>Temperature: {temperature}°C</p>
  </Card.Content>
  <Card.Footer class="flex gap-2">
    <Button on:click={onStart}>Start</Button>
    <Button variant="destructive" on:click={onStop}>Stop</Button>
  </Card.Footer>
</Card.Root>
```

#### Step 4: NOW Use It in the Page

```svelte
<!-- src/routes/dashboard/+page.svelte -->
<script lang="ts">
  import MachinePanel from "$lib/components/custom/MachinePanel.svelte";
  
  function handleStart() {
    console.log('Starting machine...');
  }
  
  function handleStop() {
    console.log('Stopping machine...');
  }
</script>

<div class="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
  <MachinePanel 
    machineName="CNC Mill #1"
    status="running"
    temperature={45}
    onStart={handleStart}
    onStop={handleStop}
  />
  
  <MachinePanel 
    machineName="CNC Mill #2"
    status="stopped"
    temperature={22}
    onStart={handleStart}
    onStop={handleStop}
  />
  
  <MachinePanel 
    machineName="Lathe #1"
    status="error"
    temperature={85}
    onStart={handleStart}
    onStop={handleStop}
  />
</div>
```

---

## Component Usage Rules

### ✅ DO:

- Import from `$lib/components/ui/[component]` for shadcn
- Import from `$lib/components/custom/[component]` for custom
- Use existing shadcn components as-is for standard UI
- Compose shadcn components together for complex UI
- Read the component's TypeScript props before using
- Check the component file to understand available variants/props
- Create components FIRST, use SECOND
- Always make components reusable
- Use TypeScript for all props

### ❌ DON'T:

- Create custom Button, Dialog, Card, Form, Input, Select, etc. if shadcn has it
- Use basic HTML `<button>`, `<input>`, `<select>` - use shadcn versions
- Invent new styling patterns - follow shadcn's conventions
- Import from `bits-ui` directly when shadcn wrapper exists
- Write UI code directly in routes/pages
- Create one-off implementations
- Skip the component creation step
- Mix business logic with inline UI

---

## When to Build Custom Components

Only build custom components when:

1. **Domain-specific** (e.g., IndustrialGauge, MachineStatus, ProductionChart)
2. **shadcn doesn't have it** AND it can't be composed from existing components
3. **After confirming** the component doesn't exist in shadcn registry

---

## Custom Component Pattern

If you must build custom, follow shadcn patterns:

- Use Tailwind utilities (follow shadcn's style)
- Use Bits UI primitives if needed for complex behavior
- Match shadcn's naming and structure conventions
- Use TypeScript for all props
- Compose from shadcn components when possible

```svelte
<script lang="ts">
  // Import shadcn components
  import { Card } from "$lib/components/ui/card";
  import { Button } from "$lib/components/ui/button";
  
  // Import Bits UI only if shadcn doesn't have wrapper
  import { Dialog } from "bits-ui";
  
  // TypeScript props
  export let title: string;
  export let value: number;
  export let onUpdate: (val: number) => void;
</script>

<!-- Use Tailwind + shadcn patterns -->
<Card.Root>
  <Card.Header>
    <Card.Title>{title}</Card.Title>
  </Card.Header>
  <Card.Content>
    <p class="text-2xl font-bold">{value}</p>
  </Card.Content>
  <Card.Footer>
    <Button on:click={() => onUpdate(value + 1)}>Increment</Button>
  </Card.Footer>
</Card.Root>
```

---

## Quick Reference - Common shadcn Components

### Forms
- Button, Input, Textarea, Select, Checkbox, Radio, Switch, Label, Form

### Layout
- Card, Separator, Tabs, Accordion, Sheet, Collapsible

### Overlays
- Dialog, Popover, Tooltip, Dropdown Menu, Context Menu, Alert Dialog

### Data Display
- Table, Data Table (with sorting/filtering), Avatar, Badge

### Feedback
- Alert, Toast, Progress, Skeleton

### Navigation
- Breadcrumb, Pagination, Navigation Menu

**Always check the registry first:** https://www.shadcn-svelte.com/docs/components

---

## Summary

**Every piece of UI must live in a component.**

1. **shadcn has it?** → Use it directly
2. **shadcn doesn't have it?** → Create reusable component FIRST → Then use it
3. **No exceptions** → Never write inline UI code in routes/pages

---

## Benefits of This Approach

✅ **Consistent, reusable codebase**  
✅ **Easy maintenance and updates**  
✅ **Claude Code can see and understand all UI components**  
✅ **Better for future modifications**  
✅ **Faster development once components exist**  
✅ **Professional, cohesive design system**

---

## Key Mantra

> **"Check first, create component second, code third!"**

1. Check shadcn registry
2. If not found, create reusable component
3. Then use it in your application

**Never skip step 2!**
