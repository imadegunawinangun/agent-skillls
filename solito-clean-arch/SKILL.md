---
name: solito-clean-arch
description: Implement clean architecture patterns for Solito (Expo + Next.js) monorepo projects with TypeScript. Use when creating new features with proper separation of concerns, domain-driven design, and repository patterns. Integrates Solito cross-platform navigation, UI/UX design systems, and provides code generators for entities, use-cases, repositories, and screens.
---

# Solito Clean Architecture Skill

Implement clean architecture patterns for Solito monorepo projects with proper domain-driven design, repository patterns, and cross-platform UI components.

## When to Use This Skill

Invoke when:
- Creating new features in a Solito project
- Implementing clean architecture with separation of concerns
- Building domain entities, use-cases, and repositories
- Creating cross-platform screens (web + native)
- Need to generate boilerplate code for CRUD operations
- Implementing UI/UX design system patterns

## Project Structure

```
packages/app/features/{feature-name}/
├── domain/
│   ├── entities/              # Business entities with logic
│   ├── use-cases/             # Application business rules
│   ├── repositories/          # Repository interfaces (contracts)
│   └── dtos/                  # Input DTOs
├── data/
│   ├── repositories/          # Repository implementations
│   ├── datasources/           # API/Local data sources
│   └── dtos/                  # API DTOs
├── components/                # Feature-specific UI components
└── screen.tsx                 # Main screen component
```

## Quick Start: Generate a New Feature

Generate complete CRUD feature boilerplate:

```bash
python3 skills/solito-clean-arch/scripts/generate_feature.py {feature-name} --crud
```

Example:
```bash
python3 skills/solito-clean-arch/scripts/generate_feature.py task
```

This creates all files for a complete CRUD feature following clean architecture.

## Core Principles

### 1. Domain Layer (Inner Circle)

Contains business logic, independent of frameworks:

- **Entities**: Core business objects with behavior
- **Use Cases**: Application-specific business rules
- **Repository Interfaces**: Define data access contracts
- **DTOs**: Data transfer objects for inputs

### 2. Data Layer

Implements data access defined by domain:

- **Repository Implementation**: Implements domain interfaces
- **Data Sources**: API clients, local storage, databases
- **API DTOs**: Data shapes for external APIs

### 3. Presentation Layer (Outer Circle)

UI components that depend on domain:

- **Screen**: Main view component managing state
- **Components**: Reusable UI elements
- **Direct Use Case Calls**: View calls use cases directly (no controller)

### 4. Dependency Rule

Dependencies point inward:
- Domain knows nothing about data or presentation
- Data depends on domain (implements interfaces)
- Presentation depends on domain (uses entities, use cases)

## Implementation Guide

### Step 1: Create Domain Entity

```typescript
// domain/entities/task.entity.ts
export class TaskEntity {
  constructor(
    public id: string,
    public title: string,
    public description?: string,
    public status: 'pending' | 'in-progress' | 'completed' = 'pending',
    public priority: 'low' | 'medium' | 'high' = 'medium',
    public dueDate?: string,
    public createdAt: string = new Date().toISOString(),
    public updatedAt: string = new Date().toISOString()
  ) {}

  markAsCompleted(): void {
    this.status = 'completed'
    this.updatedAt = new Date().toISOString()
  }

  markAsInProgress(): void {
    this.status = 'in-progress'
    this.updatedAt = new Date().toISOString()
  }

  setPriority(priority: 'low' | 'medium' | 'high'): void {
    this.priority = priority
    this.updatedAt = new Date().toISOString()
  }

  toDTO(): TaskDTO {
    return {
      id: this.id,
      title: this.title,
      description: this.description,
      status: this.status,
      priority: this.priority,
      dueDate: this.dueDate,
      createdAt: this.createdAt,
      updatedAt: this.updatedAt,
    }
  }
}

export interface TaskDTO {
  id: string
  title: string
  description?: string
  status: 'pending' | 'in-progress' | 'completed'
  priority: 'low' | 'medium' | 'high'
  dueDate?: string
  createdAt: string
  updatedAt: string
}
```

### Step 2: Define Repository Interface

```typescript
// domain/repositories/task.repository.interface.ts
import { TaskEntity } from '../entities/task.entity'
import { CreateTaskInputDTO, UpdateTaskInputDTO } from '../dtos/task.input.dto'

export interface ITaskRepository {
  getAll(): Promise<TaskEntity[]>
  getById(id: string): Promise<TaskEntity | null>
  create(input: CreateTaskInputDTO): Promise<TaskEntity>
  update(input: UpdateTaskInputDTO): Promise<TaskEntity>
  delete(id: string): Promise<void>
}
```

### Step 3: Create Input DTOs

```typescript
// domain/dtos/task.input.dto.ts
export interface CreateTaskInputDTO {
  title: string
  description?: string
  priority?: 'low' | 'medium' | 'high'
  dueDate?: string
}

export interface UpdateTaskInputDTO {
  id: string
  title?: string
  description?: string
  status?: 'pending' | 'in-progress' | 'completed'
  priority?: 'low' | 'medium' | 'high'
  dueDate?: string
}
```

### Step 4: Implement Data Source

```typescript
// data/datasources/task.api.datasource.ts
import { TaskAPIResponse, CreateTaskAPIRequest, UpdateTaskAPIRequest } from '../dtos/task.api.dto'
import { ITaskDataSource } from './task.interface.datasource'

export class TaskAPIDataSource implements ITaskDataSource {
  private static instance: TaskAPIDataSource
  private apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3000/api'

  private constructor() {}

  static getInstance(): TaskAPIDataSource {
    if (!TaskAPIDataSource.instance) {
      TaskAPIDataSource.instance = new TaskAPIDataSource()
    }
    return TaskAPIDataSource.instance
  }

  private async request<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const response = await fetch(`${this.apiUrl}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ error: 'Unknown error' }))
      throw new Error(error.error || 'Request failed')
    }

    return response.json()
  }

  async getAll(): Promise<TaskAPIResponse[]> {
    return this.request<TaskAPIResponse[]>('/tasks')
  }

  async getById(id: string): Promise<TaskAPIResponse | null> {
    try {
      return this.request<TaskAPIResponse>(`/tasks/${id}`)
    } catch {
      return null
    }
  }

  async create(input: CreateTaskAPIRequest): Promise<TaskAPIResponse> {
    return this.request<TaskAPIResponse>('/tasks', {
      method: 'POST',
      body: JSON.stringify(input),
    })
  }

  async update(input: UpdateTaskAPIRequest): Promise<TaskAPIResponse> {
    return this.request<TaskAPIResponse>(`/tasks/${input.id}`, {
      method: 'PUT',
      body: JSON.stringify(input),
    })
  }

  async delete(id: string): Promise<void> {
    await this.request<void>(`/tasks/${id}`, { method: 'DELETE' })
  }
}
```

### Step 5: Implement Repository

```typescript
// data/repositories/task.repository.impl.ts
import { TaskEntity } from '../../domain/entities/task.entity'
import { ITaskRepository } from '../../domain/repositories/task.repository.interface'
import { TaskAPIDataSource } from '../datasources/task.api.datasource'
import { ITaskDataSource } from '../datasources/task.interface.datasource'

export class TaskRepositoryImpl implements ITaskRepository {
  private static instance: TaskRepositoryImpl
  private taskDataSource: ITaskDataSource

  private constructor() {
    this.taskDataSource = TaskAPIDataSource.getInstance()
  }

  static getInstance(): TaskRepositoryImpl {
    if (!TaskRepositoryImpl.instance) {
      TaskRepositoryImpl.instance = new TaskRepositoryImpl()
    }
    return TaskRepositoryImpl.instance
  }

  async getAll(): Promise<TaskEntity[]> {
    const apiTasks = await this.taskDataSource.getAll()
    return apiTasks.map((apiTask) => this.apiTaskToEntity(apiTask))
  }

  async getById(id: string): Promise<TaskEntity | null> {
    const apiTask = await this.taskDataSource.getById(id)
    if (!apiTask) return null
    return this.apiTaskToEntity(apiTask)
  }

  async create(input: CreateTaskInputDTO): Promise<TaskEntity> {
    const apiTask = await this.taskDataSource.create({
      title: input.title,
      description: input.description,
      priority: input.priority || 'medium',
      dueDate: input.dueDate,
    })
    return this.apiTaskToEntity(apiTask)
  }

  async update(input: UpdateTaskInputDTO): Promise<TaskEntity> {
    const apiTask = await this.taskDataSource.update({
      id: input.id,
      title: input.title,
      description: input.description,
      status: input.status,
      priority: input.priority,
      dueDate: input.dueDate,
    })
    return this.apiTaskToEntity(apiTask)
  }

  async delete(id: string): Promise<void> {
    await this.taskDataSource.delete(id)
  }

  private apiTaskToEntity(apiTask: TaskAPIResponse): TaskEntity {
    return new TaskEntity(
      apiTask.id,
      apiTask.title,
      apiTask.description,
      apiTask.status,
      apiTask.priority,
      apiTask.dueDate,
      apiTask.createdAt,
      apiTask.updatedAt
    )
  }
}
```

### Step 6: Create Use Cases

```typescript
// domain/use-cases/task.use-cases.ts
import { TaskEntity } from '../entities/task.entity'
import { ITaskRepository } from '../repositories/task.repository.interface'
import { CreateTaskInputDTO, UpdateTaskInputDTO } from '../dtos/task.input.dto'

export class GetAllTasksUseCase {
  constructor(private taskRepository: ITaskRepository) {}

  async execute(): Promise<TaskEntity[]> {
    return this.taskRepository.getAll()
  }
}

export class CreateTaskUseCase {
  constructor(private taskRepository: ITaskRepository) {}

  async execute(input: CreateTaskInputDTO): Promise<TaskEntity> {
    return this.taskRepository.create(input)
  }
}

export class UpdateTaskUseCase {
  constructor(private taskRepository: ITaskRepository) {}

  async execute(input: UpdateTaskInputDTO): Promise<TaskEntity> {
    return this.taskRepository.update(input)
  }
}

export class DeleteTaskUseCase {
  constructor(private taskRepository: ITaskRepository) {}

  async execute(id: string): Promise<void> {
    return this.taskRepository.delete(id)
  }
}
```

### Step 7: Create Screen Component

```typescript
// screen.tsx
'use client'

import { useState, useEffect } from 'react'
import {
  View,
  Text,
  ScrollView,
  TouchableOpacity,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
  Alert,
} from 'react-native'
import { TaskEntity } from './domain/entities/task.entity'
import { TaskRepositoryImpl } from './data/repositories/task.repository.impl'
import {
  GetAllTasksUseCase,
  CreateTaskUseCase,
  UpdateTaskUseCase,
  DeleteTaskUseCase,
} from './domain/use-cases/task.use-cases'
import { colors, spacing, fontSizes, borderRadius } from '../../design/tokens'

export function TaskScreen() {
  const [tasks, setTasks] = useState<TaskEntity[]>([])
  const [title, setTitle] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const taskRepository = TaskRepositoryImpl.getInstance()

  const loadTasks = async () => {
    try {
      setLoading(true)
      setError(null)
      const useCase = new GetAllTasksUseCase(taskRepository)
      const data = await useCase.execute()
      setTasks(data)
    } catch (err: any) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadTasks()
  }, [])

  const handleCreateTask = async () => {
    if (!title.trim()) return

    try {
      const useCase = new CreateTaskUseCase(taskRepository)
      await useCase.execute({ title: title.trim() })
      setTitle('')
      await loadTasks()
    } catch (err: any) {
      setError(err.message)
    }
  }

  const handleToggleTask = async (task: TaskEntity) => {
    try {
      const useCase = new UpdateTaskUseCase(taskRepository)
      await useCase.execute({
        id: task.id,
        status: task.status === 'completed' ? 'pending' : 'completed',
      })
      await loadTasks()
    } catch (err: any) {
      setError(err.message)
    }
  }

  const handleDeleteTask = async (id: string) => {
    if (Platform.OS === 'web') {
      if (!window.confirm('Delete this task?')) return
    } else {
      Alert.alert('Delete Task', 'Are you sure?', [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Delete',
          style: 'destructive',
          onPress: async () => await performDelete(id),
        },
      ])
      return
    }
    await performDelete(id)
  }

  const performDelete = async (id: string) => {
    try {
      const useCase = new DeleteTaskUseCase(taskRepository)
      await useCase.execute(id)
      await loadTasks()
    } catch (err: any) {
      setError(err.message)
    }
  }

  // ... render UI
}
```

## Solito Integration

### Navigation Setup

Create web page:

```typescript
// apps/next/app/tasks/page.tsx
'use client'

import { TaskScreen } from 'app/features/task/screen'

export default function TaskPage() {
  return <TaskScreen />
}
```

Add to native navigation:

```typescript
// packages/app/navigation/native/index.tsx
import { TaskScreen } from 'app/features/task/screen'

// Add to Stack.Navigator
<Stack.Screen
  name="tasks"
  component={TaskScreen}
  options={{ title: 'Tasks' }}
/>
```

Use solito Link for navigation:

```typescript
import { Link } from 'solito/link'

<Link href="/tasks">
  <Text>Go to Tasks</Text>
</Link>
```

## UI/UX Design System

Use design tokens from `packages/app/design/tokens.ts`:

```typescript
import { colors, spacing, fontSizes, borderRadius, shadows } from '../../design/tokens'

// Colors
const styles = StyleSheet.create({
  container: {
    backgroundColor: colors.primary[50],
  },
  title: {
    color: colors.primary[900],
  },
  error: {
    color: colors.error,
  },
})

// Spacing
const card = {
  padding: spacing.lg,
  margin: spacing.md,
}

// Typography
const text = {
  fontSize: fontSizes.base,
  fontWeight: '600',
}

// Border Radius
const button = {
  borderRadius: borderRadius.lg,
}
```

### Platform-Specific Styles

```typescript
import { Platform } from 'react-native'

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#fff',
    borderRadius: borderRadius.lg,
    padding: spacing.lg,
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
})
```

## Code Generation Scripts

### Generate Complete Feature

```bash
python3 skills/solito-clean-arch/scripts/generate_feature.py {name} --crud
```

Options:
- `--crud`: Generate all CRUD operations
- `--with-api`: Include API routes
- `--with-local`: Include local storage data source

### Generate Individual Components

Generate entity only:
```bash
python3 skills/solito-clean-arch/scripts/generate_entity.py {name} --fields "title:string,completed:boolean"
```

Generate use case:
```bash
python3 skills/solito-clean-arch/scripts/generate_usecase.py {name} --type create
```

## Best Practices

### 1. Entity Design

- Entities should have business logic methods
- Keep entities immutable when possible
- Always include createdAt and updatedAt

### 2. Repository Pattern

- Interface in domain, implementation in data
- Single responsibility per repository
- Use singleton pattern for data sources

### 3. Error Handling

- Handle errors at repository level
- Return user-friendly messages in UI
- Use try-catch in async operations

### 4. State Management

- Keep state in screen component
- Use useState for local state
- Call use cases directly from view

### 5. Cross-Platform Compatibility

- Use Platform.OS for platform-specific code
- Always test on both web and native
- Handle different input methods (touch vs click)

## References

- `references/solito-patterns.md` - Solito integration patterns
- `references/clean-architecture-patterns.md` - Clean architecture best practices
- `references/ui-ux-guidelines.md` - UI/UX design system guidelines
- `references/api-routes.md` - Next.js API route templates

## Troubleshooting

### Network Request Failed

Check:
1. API_URL environment variable
2. CORS headers in API routes
3. Server is running

### TypeScript Errors

- Ensure all interfaces are properly defined
- Check import paths
- Verify DTO shapes match between layers

### Platform-Specific Issues

- Use Platform.select() for styles
- Test on both iOS/Android simulators
- Check web-specific code in Next.js
