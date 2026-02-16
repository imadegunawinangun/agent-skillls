# UI/UX Design System Guidelines

Design system implementation for Solito projects with cross-platform UI components.

## Design Tokens

### Color System

```typescript
// packages/app/design/tokens.ts
export const colors = {
  // Primary - Teal
  primary: {
    50: '#F0FDFA',
    100: '#CCFBF1',
    200: '#99F6E4',
    300: '#5EEAD4',
    400: '#2DD4BF',
    500: '#14B8A6',
    600: '#0D9488',
    700: '#0F766E',
    800: '#115E59',
    900: '#134E4A',
  },
  // Accent - Orange
  accent: {
    50: '#FFF7ED',
    100: '#FFEDD5',
    200: '#FED7AA',
    300: '#FDBA74',
    400: '#FB923C',
    500: '#F97316',
    600: '#EA580C',
    700: '#C2410C',
    800: '#9A3412',
    900: '#7C2D12',
  },
  // Neutral
  gray: {
    50: '#F9FAFB',
    100: '#F3F4F6',
    200: '#E5E7EB',
    300: '#D1D5DB',
    400: '#9CA3AF',
    500: '#6B7280',
    600: '#4B5563',
    700: '#374151',
    800: '#1F2937',
    900: '#111827',
  },
  // Semantic
  success: '#10B981',
  error: '#EF4444',
  warning: '#F59E0B',
  info: '#3B82F6',
}
```

### Spacing Scale

```typescript
export const spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  '2xl': 24,
  '3xl': 32,
  '4xl': 40,
  '5xl': 48,
  '6xl': 64,
}
```

### Typography

```typescript
export const fontSizes = {
  xs: 12,
  sm: 14,
  base: 16,
  lg: 18,
  xl: 20,
  '2xl': 24,
  '3xl': 30,
  '4xl': 36,
}

export const fontWeights = {
  normal: '400',
  medium: '500',
  semibold: '600',
  bold: '700',
}

export const lineHeights = {
  tight: 1.25,
  normal: 1.5,
  relaxed: 1.625,
  loose: 2,
}
```

### Border Radius

```typescript
export const borderRadius = {
  sm: 6,
  md: 8,
  lg: 12,
  xl: 16,
  '2xl': 20,
  full: 9999,
}
```

### Shadows (Platform-Specific)

```typescript
export const shadows = {
  none: {},
  sm: {
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 1,
  },
  md: {
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 4,
    elevation: 2,
  },
  lg: {
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.08,
    shadowRadius: 8,
    elevation: 4,
  },
}
```

## Component Patterns

### Card Component

```typescript
import { View, StyleSheet, Platform } from 'react-native'
import { colors, spacing, borderRadius } from '../../design/tokens'

interface CardProps {
  children: React.ReactNode
  variant?: 'default' | 'elevated' | 'outlined'
}

export function Card({ children, variant = 'default' }: CardProps) {
  return (
    <View style={[styles.card, styles[variant]]}>
      {children}
    </View>
  )
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#fff',
    borderRadius: borderRadius.lg,
    padding: spacing.lg,
  },
  default: {
    ...Platform.select({
      ios: {
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.05,
        shadowRadius: 8,
      },
      android: {
        elevation: 2,
      },
      web: {
        boxShadow: '0 2px 8px rgba(0, 0, 0, 0.05)',
      },
    }),
  },
  elevated: {
    ...Platform.select({
      ios: {
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 4 },
        shadowOpacity: 0.1,
        shadowRadius: 12,
      },
      android: {
        elevation: 4,
      },
      web: {
        boxShadow: '0 4px 12px rgba(0, 0, 0, 0.1)',
      },
    }),
  },
  outlined: {
    borderWidth: 1,
    borderColor: colors.gray[200],
  },
})
```

### Button Component

```typescript
import { TouchableOpacity, Text, StyleSheet } from 'react-native'
import { colors, spacing, fontSizes, borderRadius } from '../../design/tokens'

interface ButtonProps {
  title: string
  onPress: () => void
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost'
  size?: 'sm' | 'md' | 'lg'
  disabled?: boolean
  loading?: boolean
}

export function Button({
  title,
  onPress,
  variant = 'primary',
  size = 'md',
  disabled = false,
  loading = false,
}: ButtonProps) {
  return (
    <TouchableOpacity
      style={[
        styles.button,
        styles[variant],
        styles[size],
        (disabled || loading) && styles.disabled,
      ]}
      onPress={onPress}
      disabled={disabled || loading}
      activeOpacity={0.8}
    >
      <Text style={[styles.text, styles[`${variant}Text`], styles[`${size}Text`]]}>
        {loading ? 'Loading...' : title}
      </Text>
    </TouchableOpacity>
  )
}

const styles = StyleSheet.create({
  button: {
    borderRadius: borderRadius.lg,
    alignItems: 'center',
    justifyContent: 'center',
  },
  // Variants
  primary: {
    backgroundColor: colors.primary[600],
  },
  secondary: {
    backgroundColor: colors.gray[100],
  },
  outline: {
    backgroundColor: 'transparent',
    borderWidth: 1,
    borderColor: colors.gray[300],
  },
  ghost: {
    backgroundColor: 'transparent',
  },
  // Sizes
  sm: {
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.md,
  },
  md: {
    paddingVertical: spacing.md,
    paddingHorizontal: spacing.lg,
  },
  lg: {
    paddingVertical: spacing.lg,
    paddingHorizontal: spacing.xl,
  },
  // States
  disabled: {
    opacity: 0.5,
  },
  // Text styles
  text: {
    fontWeight: '600',
  },
  primaryText: {
    color: '#fff',
  },
  secondaryText: {
    color: colors.gray[700],
  },
  outlineText: {
    color: colors.gray[700],
  },
  ghostText: {
    color: colors.primary[600],
  },
  smText: {
    fontSize: fontSizes.sm,
  },
  mdText: {
    fontSize: fontSizes.base,
  },
  lgText: {
    fontSize: fontSizes.lg,
  },
})
```

### Input Component

```typescript
import { View, TextInput, Text, StyleSheet } from 'react-native'
import { colors, spacing, fontSizes, borderRadius } from '../../design/tokens'

interface InputProps {
  label?: string
  placeholder?: string
  value: string
  onChangeText: (text: string) => void
  error?: string
  multiline?: boolean
  numberOfLines?: number
  secureTextEntry?: boolean
  keyboardType?: 'default' | 'email-address' | 'numeric' | 'phone-pad'
}

export function Input({
  label,
  placeholder,
  value,
  onChangeText,
  error,
  multiline = false,
  numberOfLines = 1,
  secureTextEntry = false,
  keyboardType = 'default',
}: InputProps) {
  return (
    <View style={styles.container}>
      {label && <Text style={styles.label}>{label}</Text>}
      <TextInput
        style={[
          styles.input,
          multiline && styles.multiline,
          error && styles.inputError,
        ]}
        placeholder={placeholder}
        value={value}
        onChangeText={onChangeText}
        multiline={multiline}
        numberOfLines={multiline ? numberOfLines : 1}
        secureTextEntry={secureTextEntry}
        keyboardType={keyboardType}
        placeholderTextColor={colors.gray[400]}
      />
      {error && <Text style={styles.errorText}>{error}</Text>}
    </View>
  )
}

const styles = StyleSheet.create({
  container: {
    marginBottom: spacing.md,
  },
  label: {
    fontSize: fontSizes.sm,
    fontWeight: '500',
    color: colors.gray[700],
    marginBottom: spacing.xs,
  },
  input: {
    borderWidth: 1,
    borderColor: colors.gray[200],
    borderRadius: borderRadius.md,
    padding: spacing.md,
    fontSize: fontSizes.base,
    color: colors.gray[800],
    backgroundColor: '#fff',
  },
  multiline: {
    height: 100,
    textAlignVertical: 'top',
  },
  inputError: {
    borderColor: colors.error,
  },
  errorText: {
    fontSize: fontSizes.sm,
    color: colors.error,
    marginTop: spacing.xs,
  },
})
```

## Layout Patterns

### Container

```typescript
import { View, StyleSheet } from 'react-native'
import { spacing } from '../../design/tokens'

interface ContainerProps {
  children: React.ReactNode
  size?: 'sm' | 'md' | 'lg' | 'xl' | 'full'
}

export function Container({ children, size = 'lg' }: ContainerProps) {
  return (
    <View style={[styles.container, styles[size]]}>
      {children}
    </View>
  )
}

const styles = StyleSheet.create({
  container: {
    width: '100%',
    marginHorizontal: 'auto',
  },
  sm: {
    maxWidth: 640,
    padding: spacing.lg,
  },
  md: {
    maxWidth: 768,
    padding: spacing.lg,
  },
  lg: {
    maxWidth: 1024,
    padding: spacing.lg,
  },
  xl: {
    maxWidth: 1280,
    padding: spacing.lg,
  },
  full: {
    maxWidth: '100%',
    padding: spacing.lg,
  },
})
```

### Stack (Flexbox)

```typescript
import { View, StyleSheet } from 'react-native'
import { spacing } from '../../design/tokens'

interface StackProps {
  children: React.ReactNode
  spacing?: keyof typeof spacing
  direction?: 'row' | 'column'
  align?: 'flex-start' | 'center' | 'flex-end' | 'stretch'
  justify?: 'flex-start' | 'center' | 'flex-end' | 'space-between' | 'space-around'
}

export function Stack({
  children,
  spacing: space = 'md',
  direction = 'column',
  align = 'stretch',
  justify = 'flex-start',
}: StackProps) {
  return (
    <View
      style={[
        styles.stack,
        { gap: spacing[space] },
        { flexDirection: direction },
        { alignItems: align },
        { justifyContent: justify },
      ]}
    >
      {children}
    </View>
  )
}

const styles = StyleSheet.create({
  stack: {
    flexDirection: 'column',
  },
})
```

## Platform-Specific Guidelines

### Touch Targets

Minimum touch target size:
- **Mobile:** 44x44 points (iOS), 48x48dp (Android)
- **Web:** Follow WCAG 2.1 guidelines (44x44 CSS pixels)

```typescript
const styles = StyleSheet.create({
  touchable: {
    minWidth: 44,
    minHeight: 44,
    justifyContent: 'center',
    alignItems: 'center',
  },
})
```

### Safe Areas

```typescript
import { useSafeAreaInsets } from 'react-native-safe-area-context'
import { View, StyleSheet } from 'react-native'

export function SafeScreen({ children }: { children: React.ReactNode }) {
  const insets = useSafeAreaInsets()

  return (
    <View style={[styles.container, { paddingTop: insets.top }]}>
      {children}
    </View>
  )
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
})
```

### Platform Detection

```typescript
import { Platform } from 'react-native'

// Conditional styles
const styles = StyleSheet.create({
  item: {
    padding: spacing.lg,
    ...Platform.select({
      ios: {
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 1 },
        shadowOpacity: 0.05,
        shadowRadius: 4,
      },
      android: {
        elevation: 1,
      },
      web: {
        boxShadow: '0 1px 4px rgba(0, 0, 0, 0.05)',
      },
    }),
  },
})
```

## Responsive Design

### Breakpoint Hook

```typescript
import { useWindowDimensions } from 'react-native'

export function useBreakpoint() {
  const { width } = useWindowDimensions()

  return {
    isMobile: width < 640,
    isTablet: width >= 640 && width < 1024,
    isDesktop: width >= 1024,
    width,
  }
}

// Usage
export function ResponsiveComponent() {
  const { isMobile, isDesktop } = useBreakpoint()

  return (
    <View style={{ flexDirection: isDesktop ? 'row' : 'column' }}>
      {/* Content */}
    </View>
  )
}
```

## Animation Guidelines

### Standard Durations

```typescript
export const durations = {
  instant: 0,
  fast: 150,
  normal: 250,
  slow: 350,
}
```

### Standard Easings

```typescript
export const easings = {
  easeIn: 'ease-in',
  easeOut: 'ease-out',
  easeInOut: 'ease-in-out',
  spring: 'cubic-bezier(0.34, 1.56, 0.64, 1)',
}
```

### Animation Example

```typescript
import { Animated } from 'react-native'

export function FadeIn({ children }: { children: React.ReactNode }) {
  const fadeAnim = useRef(new Animated.Value(0)).current

  useEffect(() => {
    Animated.timing(fadeAnim, {
      toValue: 1,
      duration: 250,
      useNativeDriver: true,
    }).start()
  }, [])

  return (
    <Animated.View style={{ opacity: fadeAnim }}>
      {children}
    </Animated.View>
  )
}
```

## Accessibility

### Accessibility Props

```typescript
<TouchableOpacity
  accessible={true}
  accessibilityLabel="Add new task"
  accessibilityHint="Double tap to create a new task"
  accessibilityRole="button"
  onPress={handlePress}
>
  <Text>Add Task</Text>
</TouchableOpacity>
```

### Screen Reader Support

```typescript
import { AccessibilityInfo } from 'react-native'

// Check if screen reader is enabled
const [screenReaderEnabled, setScreenReaderEnabled] = useState(false)

useEffect(() => {
  AccessibilityInfo.isScreenReaderEnabled().then(setScreenReaderEnabled)
  
  const subscription = AccessibilityInfo.addEventListener(
    'screenReaderChanged',
    setScreenReaderEnabled
  )

  return () => subscription.remove()
}, [])
```

### Color Contrast

Ensure minimum contrast ratios:
- **Normal text (14sp+):** 4.5:1
- **Large text (18sp+):** 3:1
- **UI components:** 3:1

```typescript
// Check contrast (simplified)
function getContrastRatio(color1: string, color2: string): number {
  // Implementation to calculate WCAG contrast ratio
  return 4.5 // Example
}
```

## Best Practices

### 1. Consistency
- Use design tokens for all values
- Maintain consistent spacing
- Apply consistent border radius

### 2. Performance
- Use StyleSheet.create()
- Avoid inline styles
- Optimize images

### 3. Maintainability
- Keep components small and focused
- Use composition over configuration
- Document component props

### 4. Testing
- Test on both platforms
- Test different screen sizes
- Test with screen readers

### 5. Error States
- Always show loading states
- Handle errors gracefully
- Provide clear error messages
