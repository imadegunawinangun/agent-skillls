# Solito Integration Patterns

Integration patterns for combining clean architecture with Solito cross-platform navigation.

## Navigation Architecture

### File-Based Routing

**Web (Next.js App Router):**
```
apps/next/app/
├── page.tsx                    # Home
├── todos/
│   └── page.tsx               # /todos
└── users/
    └── [userId]/
        └── page.tsx           # /users/:userId
```

**Native (Expo Router):**
```
apps/expo/app/
├── index.tsx                   # Home
├── todos.tsx                  # /todos
└── users/
    └── [userId].tsx           # /users/:userId
```

### Shared Screen Components

Both platforms render the same screen component:

```typescript
// apps/next/app/todos/page.tsx
'use client'

import { TodoScreen } from 'app/features/todo/screen'

export default function TodoPage() {
  return <TodoScreen />
}
```

```typescript
// apps/expo/app/todos.tsx
import { TodoScreen } from 'app/features/todo/screen'

export default TodoScreen
```

## Navigation Patterns

### Using Solito Link

Always use Solito's Link component for cross-platform navigation:

```typescript
import { Link } from 'solito/link'
import { Text, View } from 'react-native'

export function HomeScreen() {
  return (
    <View>
      <Link href="/todos">
        <Text>Go to Todos</Text>
      </Link>
    </View>
  )
}
```

### Programmatic Navigation

Use useRouter for programmatic navigation:

```typescript
import { useRouter } from 'solito/router'

export function HomeScreen() {
  const router = useRouter()

  const handleNavigate = () => {
    router.push('/todos')
  }

  const handleReplace = () => {
    router.replace('/todos')
  }

  const handleBack = () => {
    router.back()
  }

  return (
    <Button onPress={handleNavigate} title="Go to Todos" />
  )
}
```

### Navigation with Parameters

Pass parameters using query strings:

```typescript
// Navigate with params
router.push({
  pathname: '/todos/[id]',
  query: { id: '123' }
})

// Or
router.push('/todos/123')
```

### Native Stack Navigation

```typescript
// packages/app/navigation/native/index.tsx
import { createNativeStackNavigator } from '@react-navigation/native-stack'
import { HomeScreen } from 'app/features/home/screen'
import { TodoScreen } from 'app/features/todo/screen'
import { TodoDetailScreen } from 'app/features/todo/detail-screen'

const Stack = createNativeStackNavigator<{
  home: undefined
  todos: undefined
  'todo-detail': { id: string }
}>()

export function NativeNavigation() {
  return (
    <Stack.Navigator>
      <Stack.Screen
        name="home"
        component={HomeScreen}
        options={{ title: 'Home' }}
      />
      <Stack.Screen
        name="todos"
        component={TodoScreen}
        options={{ title: 'Todos' }}
      />
      <Stack.Screen
        name="todo-detail"
        component={TodoDetailScreen}
        options={{ title: 'Todo Detail' }}
      />
    </Stack.Navigator>
  )
}
```

### Navigation Provider

```typescript
// packages/app/provider/navigation/index.native.tsx
import { NavigationContainer } from '@react-navigation/native'
import * as Linking from 'expo-linking'
import { useMemo } from 'react'

export function NavigationProvider({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <NavigationContainer
      linking={useMemo(
        () => ({
          prefixes: [Linking.createURL('/')],
          config: {
            initialRouteName: 'home',
            screens: {
              home: '',
              todos: 'todos',
              'todo-detail': 'todos/:id',
            },
          },
        }),
        []
      )}
    >
      {children}
    </NavigationContainer>
  )
}
```

## Clean Architecture + Solito Integration

### Screen Component Pattern

```typescript
// features/todo/screen.tsx
'use client'

import { useState, useEffect } from 'react'
import { View, Text, ScrollView } from 'react-native'
import { useRouter } from 'solito/router'
import { TodoEntity } from './domain/entities/todo.entity'
import { TodoRepositoryImpl } from './data/repositories/todo.repository.impl'
import { GetAllTodosUseCase } from './domain/use-cases/todo.use-cases'

export function TodoScreen() {
  const [todos, setTodos] = useState<TodoEntity[]>([])
  const router = useRouter()
  const todoRepository = TodoRepositoryImpl.getInstance()

  useEffect(() => {
    loadTodos()
  }, [])

  const loadTodos = async () => {
    const useCase = new GetAllTodosUseCase(todoRepository)
    const data = await useCase.execute()
    setTodos(data)
  }

  const handleTodoPress = (todo: TodoEntity) => {
    router.push(`/todos/${todo.id}`)
  }

  return (
    <ScrollView>
      {todos.map((todo) => (
        <TouchableOpacity
          key={todo.id}
          onPress={() => handleTodoPress(todo)}
        >
          <Text>{todo.title}</Text>
        </TouchableOpacity>
      ))}
    </ScrollView>
  )
}
```

### Detail Screen with Params

```typescript
// features/todo/detail-screen.tsx
'use client'

import { useState, useEffect } from 'react'
import { View, Text } from 'react-native'
import { useRouter, useSearchParams } from 'solito/navigation'
import { TodoEntity } from './domain/entities/todo.entity'
import { TodoRepositoryImpl } from './data/repositories/todo.repository.impl'
import { GetTodoByIdUseCase } from './domain/use-cases/todo.use-cases'

export function TodoDetailScreen() {
  const [todo, setTodo] = useState<TodoEntity | null>(null)
  const params = useSearchParams()
  const id = params.get('id')
  const todoRepository = TodoRepositoryImpl.getInstance()

  useEffect(() => {
    if (id) {
      loadTodo(id)
    }
  }, [id])

  const loadTodo = async (todoId: string) => {
    const useCase = new GetTodoByIdUseCase(todoRepository)
    const data = await useCase.execute(todoId)
    setTodo(data)
  }

  if (!todo) {
    return <Text>Loading...</Text>
  }

  return (
    <View>
      <Text>{todo.title}</Text>
      <Text>{todo.description}</Text>
    </View>
  )
}
```

## Platform-Specific Patterns

### Conditional Platform Code

```typescript
import { Platform } from 'react-native'

const styles = StyleSheet.create({
  container: {
    ...Platform.select({
      ios: {
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.1,
        shadowRadius: 4,
      },
      android: {
        elevation: 4,
      },
      web: {
        boxShadow: '0 2px 4px rgba(0, 0, 0, 0.1)',
      },
    }),
  },
})
```

### Platform-Specific Behavior

```typescript
const handleDelete = (id: string) => {
  if (Platform.OS === 'web') {
    if (window.confirm('Delete this item?')) {
      performDelete(id)
    }
  } else {
    Alert.alert(
      'Delete Item',
      'Are you sure?',
      [
        { text: 'Cancel', style: 'cancel' },
        { text: 'Delete', style: 'destructive', onPress: () => performDelete(id) },
      ]
    )
  }
}
```

### Platform-Specific Files

Create separate files for platform-specific implementations:

```
packages/app/components/
├── date-picker.tsx           # Re-exports platform-specific version
├── date-picker.web.tsx       # Web implementation
└── date-picker.native.tsx    # Native implementation
```

```typescript
// date-picker.tsx
export { DatePicker } from './date-picker.native'
```

## State Management Integration

### Using Zustand with Clean Architecture

```typescript
// store/todo.store.ts
import { create } from 'zustand'
import { TodoEntity } from '../features/todo/domain/entities/todo.entity'
import { TodoRepositoryImpl } from '../features/todo/data/repositories/todo.repository.impl'
import { GetAllTodosUseCase } from '../features/todo/domain/use-cases/todo.use-cases'

interface TodoStore {
  todos: TodoEntity[]
  loading: boolean
  error: string | null
  fetchTodos: () => Promise<void>
}

export const useTodoStore = create<TodoStore>((set) => ({
  todos: [],
  loading: false,
  error: null,
  fetchTodos: async () => {
    set({ loading: true, error: null })
    try {
      const repository = TodoRepositoryImpl.getInstance()
      const useCase = new GetAllTodosUseCase(repository)
      const todos = await useCase.execute()
      set({ todos, loading: false })
    } catch (error: any) {
      set({ error: error.message, loading: false })
    }
  },
}))
```

## Best Practices

### 1. Keep Navigation Simple
- Use shared screen components
- Let use cases handle business logic
- Keep navigation logic minimal in screens

### 2. Type Safety
```typescript
// Define route types
type AppRoutes = {
  home: undefined
  todos: undefined
  'todo-detail': { id: string }
}

const Stack = createNativeStackNavigator<AppRoutes>()
```

### 3. Deep Linking
Configure deep linking in navigation provider for both platforms.

### 4. Platform Testing
Always test navigation on:
- iOS simulator
- Android emulator
- Web browser

### 5. URL Parameters
- Use consistent parameter names
- Validate params before use
- Handle missing params gracefully
