---
name: remotion
description: Remotion (React) арқылы бағдарламалық видео жасау - композициялар, interpolate/spring анимациялары, тізбектер, аудио/видео, субтитр, 3D, рендер (npx remotion render) және @remotion/player. Пайдаланушы "Remotion", "React видео", "remotion render" десе немесе Remotion жобасымен жұмыс сұраса қолдан.
---

# Remotion Video Generation Skill

<!-- INSTALL_MODE: lite -->

Remotion is a framework for creating videos programmatically using React.

---

## Forbidden Patterns

These **will break your renders** (flickering, desynced, or failed):

| Pattern | Why Broken | Use Instead |
|---------|------------|-------------|
| CSS `transition-*` | Not frame-synchronized | `interpolate()` |
| CSS `animation` | Not frame-synchronized | `spring()` |
| Tailwind `animate-*` | Uses CSS animations | `useCurrentFrame()` + inline styles |
| Tailwind `transition-*` | Uses CSS transitions | `interpolate()` |
| Framer Motion | Async, not frame-based | Remotion's `spring()` |
| GSAP | Async, not frame-based | Remotion's `interpolate()` |
| `setTimeout` / `setInterval` | Wall-clock time, not video time | Frame-based logic |
| `requestAnimationFrame` | Browser-controlled | `useCurrentFrame()` |
| R3F `useFrame()` | Not Remotion-controlled | `useCurrentFrame()` |

**Golden Rule**: ALL animations MUST be driven by `useCurrentFrame()`.

```tsx
// WRONG - will flicker
<div className="transition-opacity duration-300" style={{ opacity: show ? 1 : 0 }}>

// CORRECT - frame-synchronized
const frame = useCurrentFrame();
const opacity = interpolate(frame, [0, 30], [0, 1], { extrapolateRight: 'clamp' });
<div style={{ opacity }}>
```

---

## Quick Start

```bash
npx create-video@latest      # Create project
npx remotion studio          # Start development
```

### Essential Pattern

```tsx
import { useCurrentFrame, useVideoConfig, interpolate, AbsoluteFill } from 'remotion';

export const MyVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Always use fps for time-based values (e.g., 2 seconds = 2 * fps)
  const opacity = interpolate(frame, [0, 1 * fps], [0, 1], {
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ backgroundColor: 'white' }}>
      <h1 style={{ opacity }}>Hello Remotion!</h1>
    </AbsoluteFill>
  );
};
```

### Register in Root.tsx

```tsx
import { Composition } from 'remotion';
import { MyVideo } from './MyVideo';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="MyVideo"
      component={MyVideo}
      durationInFrames={5 * 30}  // 5 seconds at 30fps
      fps={30}
      width={1920}
      height={1080}
    />
  );
};
```

---

## Technical Reference (Remotion Official)

For detailed patterns, see Remotion's official rules:

| Topic | Local Path | GitHub URL |
|-------|------------|------------|
| Animations | [rules/remotion-official/animations.md](rules/remotion-official/animations.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/animations.md) |
| Springs & Easing | [rules/remotion-official/timing.md](rules/remotion-official/timing.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/timing.md) |
| Sequences & Series | [rules/remotion-official/sequencing.md](rules/remotion-official/sequencing.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/sequencing.md) |
| Video | [rules/remotion-official/videos.md](rules/remotion-official/videos.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/videos.md) |
| Audio | [rules/remotion-official/audio.md](rules/remotion-official/audio.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/audio.md) |
| Images | [rules/remotion-official/images.md](rules/remotion-official/images.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/images.md) |
| Fonts | [rules/remotion-official/fonts.md](rules/remotion-official/fonts.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/fonts.md) |
| Compositions | [rules/remotion-official/compositions.md](rules/remotion-official/compositions.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/compositions.md) |
| Transitions | [rules/remotion-official/transitions.md](rules/remotion-official/transitions.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/transitions.md) |
| 3D (Three.js) | [rules/remotion-official/3d.md](rules/remotion-official/3d.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/3d.md) |
| Tailwind | [rules/remotion-official/tailwind.md](rules/remotion-official/tailwind.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/tailwind.md) |
| Text Animations | [rules/remotion-official/text-animations.md](rules/remotion-official/text-animations.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/text-animations.md) |
| Charts | [rules/remotion-official/charts.md](rules/remotion-official/charts.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/charts.md) |
| Captions | [rules/remotion-official/display-captions.md](rules/remotion-official/display-captions.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/display-captions.md) |
| GIFs | [rules/remotion-official/gifs.md](rules/remotion-official/gifs.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/gifs.md) |
| Lottie | [rules/remotion-official/lottie.md](rules/remotion-official/lottie.md) | [GitHub](https://github.com/remotion-dev/remotion/blob/main/packages/skills/skills/remotion/rules/lottie.md) |

> **Note**: Local paths work if installed with `--deep` flag. Otherwise, use the GitHub URLs.

---

## Our Guides (Original Content)

- [rules/rendering.md](rules/rendering.md) - CLI commands and programmatic rendering
- [rules/player.md](rules/player.md) - Web embedding with @remotion/player

---

## CLI Commands

### Development
```bash
npx remotion studio              # Start Studio
npx remotion studio --port=3001  # Custom port
```

### Rendering
```bash
# Basic render
npx remotion render src/index.ts CompositionId out/video.mp4

# With props
npx remotion render src/index.ts MyVideo out/video.mp4 \
  --props='{"title":"Hello"}'

# Specific frames
npx remotion render src/index.ts MyVideo out/video.mp4 --frames=0-100

# Custom codec & quality
npx remotion render src/index.ts MyVideo out/video.mp4 \
  --codec=h264 --crf=18

# Render still image
npx remotion still src/index.ts MyVideo out/thumb.png --frame=30

# List all compositions
npx remotion compositions src/index.ts
```

### Codecs
| Codec | Format | Use Case |
|-------|--------|----------|
| `h264` | MP4 | Default, most compatible |
| `h265` | MP4 | Smaller files |
| `vp9` | WebM | Web delivery |
| `prores` | MOV | Professional editing |
| `gif` | GIF | Short loops |

---

## Packages

| Package | Purpose | Install |
|---------|---------|---------|
| `remotion` | Core library | Included |
| `@remotion/cli` | CLI tools | Included |
| `@remotion/media` | Video/Audio components | `npx remotion add @remotion/media` |
| `@remotion/player` | Web player | `npx remotion add @remotion/player` |
| `@remotion/transitions` | Scene transitions | `npx remotion add @remotion/transitions` |
| `@remotion/three` | 3D with Three.js | `npx remotion add @remotion/three` |
| `@remotion/captions` | Subtitles | `npx remotion add @remotion/captions` |
| `@remotion/google-fonts` | Google Fonts | `npx remotion add @remotion/google-fonts` |
| `@remotion/lottie` | Lottie animations | `npx remotion add @remotion/lottie` |

---

## AI Workflow: MANDATORY Verification

**You MUST follow this workflow when generating Remotion code.**

### Step 1: Generate
Create video components following the patterns above. **Respect forbidden patterns.**

### Step 2: Register
Add composition to `src/Root.tsx`.

### Step 3: Verify (REQUIRED)
Run render and fix ALL errors:
```bash
npx remotion render src/index.ts MyVideo out/video.mp4
```

### Step 4: Fix Loop
If render fails:
1. Read error message
2. Fix the source code
3. Run render again
4. Repeat until success

**DO NOT notify user until render passes.**

### Step 5: Report
Only after successful render:
- Confirm video rendered
- Output path and file size

### Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `Cannot find module` | Missing import | Add import statement |
| `input range must be monotonic` | Keyframes not ascending | Fix array order in `interpolate()` |
| `fps must be positive` | Missing fps | Pass `fps` from `useVideoConfig()` |
| `Composition not found` | Not registered | Check `Root.tsx` |

---

## Attribution

Technical patterns reference [Remotion's official skill](https://github.com/remotion-dev/remotion/tree/main/packages/skills).
AI workflow, CLI reference, and rendering/player guides are original content.
