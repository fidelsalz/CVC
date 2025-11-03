# Agent Bashrc Creation Guide

## Purpose
Each agent user gets a customized `.bashrc` file with unique color coding and prompt to visually distinguish their terminal sessions.

## Bashrc File Naming
- Name format: `{agentname}bashrc` (lowercase, no underscore)
- Examples: `hexagonagent1bashrc`, `portsagentbashrc`, `adaptersagentbashrc`, `infraagentbashrc`, `orchestratorbashrc`
- Location: `/home/fidel/Developer/I40/CVCPeru/cvcmeterapp1/backend/src/`

## Bashrc Template

```bash
# .bashrc for {agentname}
# Source global definitions
if [ -f /etc/bashrc ]; then
    . /etc/bashrc
fi

# User-specific aliases and functions
alias ll='ls -lah'
alias la='ls -A'
alias l='ls -CF'

# Set PATH for global npm packages
export PATH=~/.npm-global/bin:$PATH

# Set terminal background to {color_name} and text colors
echo -ne '\e]11;rgb:{R}/{G}/{B}\a'  # {color_name} background

# {AgentName} Agent - {color_name} prompt with agent name and shortened path (last directory only)
export PS1='\[\033[1;{color_code}m\]{agentname}\[\033[0m\] \[\033[{color_code}m\]\W\[\033[0m\] \[\033[1;{color_code}m\]→\[\033[0m\] '

# Set editor
export EDITOR=nano

# History configuration
export HISTSIZE=1000
export HISTFILESIZE=2000
export HISTCONTROL=ignoredups:ignorespace
```

## Color Reference

| Agent | Color | RGB Value | Prompt Code | Used For |
|-------|-------|-----------|-------------|----------|
| hexagonagent1 | Light Blue | e6/f2/ff | 34 | Hexagon readings domain |
| portsagent | Light Green | e6/ff/e6 | 32 | Port abstractions |
| adaptersagent | Light Yellow | ff/ff/e6 | 33 | Adapter implementations |
| infraagent | Light Gray | f0/f0/f0 | 37 | Infrastructure setup |
| orchestrator | Light Magenta | ff/e6/ff | 35 | Dependency orchestration |

## ANSI Color Codes

### Full Reference
- **30** = Black ❌ UNAVAILABLE
- **31** = Red ⚠️ AVAILABLE
- **32** = Green ❌ IN USE (portsagent)
- **33** = Yellow ❌ IN USE (adaptersagent)
- **34** = Blue ❌ IN USE (hexagonagent1)
- **35** = Magenta ❌ IN USE (orchestrator)
- **36** = Cyan ⚠️ AVAILABLE
- **37** = White ❌ IN USE (infraagent)

### Currently Used Colors (DO NOT REUSE)
| Code | Color | Agent | RGB |
|------|-------|-------|-----|
| 32 | Green | portsagent | e6/ff/e6 |
| 33 | Yellow | adaptersagent | ff/ff/e6 |
| 34 | Blue | hexagonagent1 | e6/f2/ff |
| 35 | Magenta | orchestrator | ff/e6/ff |
| 37 | White/Gray | infraagent | f0/f0/f0 |

### Available for New Agents
- **31** = Red
- **36** = Cyan

Format: `\[\033[1;{code}m\]` = Bold color, `\[\033[0m\]` = Reset

## Steps to Create New Agent Bashrc

1. **Choose a unique color** from the **Available for New Agents** list
   - **31** (Red) - available
   - **36** (Cyan) - available
   - DO NOT reuse colors from "Currently Used Colors (DO NOT REUSE)" section
   - See ANSI Color Codes section for status

2. **Fill in the template:**
   - `{agentname}` = lowercase agent name (e.g., `hexagonagent1`)
   - `{AgentName}` = Capitalized agent name (e.g., `Hexagon Agent #1`)
   - `{color_name}` = Color description (e.g., `Light Blue`)
   - `{R}/{G}/{B}` = RGB values in hex (e.g., `e6/f2/ff`)
   - `{color_code}` = ANSI color code (e.g., `34`)

3. **Save as:** `{agentname}bashrc` in `/home/fidel/Developer/I40/CVCPeru/cvcmeterapp1/backend/src/`

4. **Deploy to user home:**
   ```bash
   cp /home/fidel/Developer/I40/CVCPeru/cvcmeterapp1/backend/src/{agentname}bashrc /home/{agentname}/.bashrc
   chown {agentname}:{agentname} /home/{agentname}/.bashrc
   chmod 644 /home/{agentname}/.bashrc
   ```

5. **Verify:**
   ```bash
   su - {agentname}
   # Check if prompt and colors display correctly
   ```

## Example: Creating bashrc for New Agent

**For a hypothetical "metering_agent":**

1. Choose color: Cyan (Light Cyan: `e6/ff/ff`, code: `36`)

2. Create file: `/home/fidel/Developer/I40/CVCPeru/cvcmeterapp1/backend/src/meteringagentbashrc`

3. Template with values filled:
   ```bash
   # .bashrc for meteringagent
   # Source global definitions
   if [ -f /etc/bashrc ]; then
       . /etc/bashrc
   fi

   # User-specific aliases and functions
   alias ll='ls -lah'
   alias la='ls -A'
   alias l='ls -CF'

   # Set PATH for global npm packages
   export PATH=~/.npm-global/bin:$PATH

   # Set terminal background to light cyan and text colors
   echo -ne '\e]11;rgb:e6/ff/ff\a'  # Light cyan background

   # Metering Agent - Cyan prompt with agent name and shortened path (last directory only)
   export PS1='\[\033[1;36m\]meteringagent\[\033[0m\] \[\033[36m\]\W\[\033[0m\] \[\033[1;36m\]→\[\033[0m\] '

   # Set editor
   export EDITOR=nano

   # History configuration
   export HISTSIZE=1000
   export HISTFILESIZE=2000
   export HISTCONTROL=ignoredups:ignorespace
   ```

4. Deploy and verify as shown in step 4-5 above.

## Notes

- Always use **unique colors** to distinguish agents visually
- The RGB background color + ANSI prompt code should match semantically for consistency
- Aliases and PATH settings are standard across all agents (copy as-is)
- History settings are consistent (copy as-is)
- EDITOR defaults to `nano` (can be customized per agent if needed)
