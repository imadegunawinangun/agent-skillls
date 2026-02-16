# API Routes Templates

Next.js App Router API route templates for clean architecture backend.

## Basic CRUD Routes

### List Route (GET)

```typescript
// apps/next/app/api/{resource}/route.ts
import { NextRequest, NextResponse } from 'next/server'

// Import your repository from domain layer
import { TodoRepositoryImpl } from 'app/features/todo/data/repositories/todo.repository.impl'

const todoRepository = TodoRepositoryImpl.getInstance()

export async function GET(request: NextRequest) {
  try {
    const todos = await todoRepository.getAll()
    return NextResponse.json({ todos }, {
      headers: getCorsHeaders(),
    })
  } catch (error) {
    console.error('Error fetching todos:', error)
    return NextResponse.json(
      { error: 'Failed to fetch todos' },
      { status: 500, headers: getCorsHeaders() }
    )
  }
}

export async function OPTIONS() {
  return new NextResponse(null, {
    status: 200,
    headers: {
      ...getCorsHeaders(),
      'Access-Control-Max-Age': '86400',
    },
  })
}

function getCorsHeaders() {
  return {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization',
  }
}
```

### Create Route (POST)

```typescript
// apps/next/app/api/{resource}/route.ts
export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    
    // Validate input
    if (!body.title || typeof body.title !== 'string') {
      return NextResponse.json(
        { error: 'Title is required' },
        { status: 400, headers: getCorsHeaders() }
      )
    }

    const todo = await todoRepository.create({
      title: body.title,
      description: body.description,
    })

    return NextResponse.json({ todo }, {
      status: 201,
      headers: getCorsHeaders(),
    })
  } catch (error: any) {
    console.error('Error creating todo:', error)
    return NextResponse.json(
      { error: error.message || 'Failed to create todo' },
      { status: 400, headers: getCorsHeaders() }
    )
  }
}
```

### Dynamic Route (Single Resource)

```typescript
// apps/next/app/api/{resource}/[id]/route.ts
import { NextRequest, NextResponse } from 'next/server'
import { TodoRepositoryImpl } from 'app/features/todo/data/repositories/todo.repository.impl'

const todoRepository = TodoRepositoryImpl.getInstance()

// GET /api/todos/[id]
export async function GET(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  try {
    const todo = await todoRepository.getById(params.id)
    
    if (!todo) {
      return NextResponse.json(
        { error: 'Todo not found' },
        { status: 404, headers: getCorsHeaders() }
      )
    }

    return NextResponse.json({ todo }, { headers: getCorsHeaders() })
  } catch (error) {
    console.error('Error fetching todo:', error)
    return NextResponse.json(
      { error: 'Failed to fetch todo' },
      { status: 500, headers: getCorsHeaders() }
    )
  }
}

// PUT /api/todos/[id]
export async function PUT(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  try {
    const body = await request.json()

    const todo = await todoRepository.update({
      id: params.id,
      title: body.title,
      description: body.description,
      completed: body.completed,
    })

    return NextResponse.json({ todo }, { headers: getCorsHeaders() })
  } catch (error: any) {
    console.error('Error updating todo:', error)
    
    if (error.message === 'Todo not found') {
      return NextResponse.json(
        { error: 'Todo not found' },
        { status: 404, headers: getCorsHeaders() }
      )
    }

    return NextResponse.json(
      { error: error.message || 'Failed to update todo' },
      { status: 400, headers: getCorsHeaders() }
    )
  }
}

// DELETE /api/todos/[id]
export async function DELETE(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  try {
    await todoRepository.delete(params.id)
    return NextResponse.json(
      { success: true },
      { headers: getCorsHeaders() }
    )
  } catch (error: any) {
    console.error('Error deleting todo:', error)
    
    if (error.message === 'Todo not found') {
      return NextResponse.json(
        { error: 'Todo not found' },
        { status: 404, headers: getCorsHeaders() }
      )
    }

    return NextResponse.json(
      { error: 'Failed to delete todo' },
      { status: 500, headers: getCorsHeaders() }
    )
  }
}

export async function OPTIONS() {
  return new NextResponse(null, {
    status: 200,
    headers: {
      ...getCorsHeaders(),
      'Access-Control-Max-Age': '86400',
    },
  })
}

function getCorsHeaders() {
  return {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization',
  }
}
```

## In-Memory Repository Example

For development/testing without a database:

```typescript
// apps/next/app/api/todos/route.ts
import { NextRequest, NextResponse } from 'next/server'
import { TodoEntity } from 'app/features/todo/domain/entities/todo.entity'

// In-memory storage
class TodoInMemoryRepository {
  private todos: TodoEntity[] = []
  private idCounter = 1

  async getAll(): Promise<TodoEntity[]> {
    return [...this.todos]
  }

  async getById(id: string): Promise<TodoEntity | null> {
    return this.todos.find(t => t.id === id) || null
  }

  async create(input: { title: string; description?: string }): Promise<TodoEntity> {
    const todo = new TodoEntity(
      String(this.idCounter++),
      input.title,
      input.description,
      false,
      new Date().toISOString(),
      new Date().toISOString()
    )
    this.todos.push(todo)
    return todo
  }

  async update(input: {
    id: string
    title?: string
    description?: string
    completed?: boolean
  }): Promise<TodoEntity> {
    const index = this.todos.findIndex(t => t.id === input.id)
    if (index === -1) {
      throw new Error('Todo not found')
    }

    const existing = this.todos[index]!
    const updated = new TodoEntity(
      existing.id,
      input.title ?? existing.title,
      input.description ?? existing.description,
      input.completed ?? existing.completed,
      existing.createdAt,
      new Date().toISOString()
    )

    this.todos[index] = updated
    return updated
  }

  async delete(id: string): Promise<void> {
    const index = this.todos.findIndex(t => t.id === id)
    if (index === -1) {
      throw new Error('Todo not found')
    }
    this.todos.splice(index, 1)
  }
}

const todoRepository = new TodoInMemoryRepository()

// ... implement GET, POST, PUT, DELETE handlers
```

## Database Integration

### With Prisma

```typescript
// lib/prisma.ts
import { PrismaClient } from '@prisma/client'

const globalForPrisma = global as unknown as { prisma: PrismaClient }

export const prisma = globalForPrisma.prisma || new PrismaClient()

if (process.env.NODE_ENV !== 'production') {
  globalForPrisma.prisma = prisma
}
```

```typescript
// apps/next/app/api/todos/route.ts
import { NextRequest, NextResponse } from 'next/server'
import { prisma } from '@/lib/prisma'

export async function GET() {
  try {
    const todos = await prisma.todo.findMany({
      orderBy: { createdAt: 'desc' },
    })
    return NextResponse.json({ todos }, { headers: getCorsHeaders() })
  } catch (error) {
    console.error('Database error:', error)
    return NextResponse.json(
      { error: 'Database error' },
      { status: 500, headers: getCorsHeaders() }
    )
  }
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    
    const todo = await prisma.todo.create({
      data: {
        title: body.title,
        description: body.description,
        completed: false,
      },
    })

    return NextResponse.json({ todo }, {
      status: 201,
      headers: getCorsHeaders(),
    })
  } catch (error) {
    console.error('Database error:', error)
    return NextResponse.json(
      { error: 'Failed to create todo' },
      { status: 500, headers: getCorsHeaders() }
    )
  }
}
```

## Error Handling

### Custom Error Classes

```typescript
// lib/errors.ts
export class APIError extends Error {
  constructor(
    message: string,
    public statusCode: number,
    public code: string
  ) {
    super(message)
    this.name = 'APIError'
  }
}

export class ValidationError extends APIError {
  constructor(message: string) {
    super(message, 400, 'VALIDATION_ERROR')
  }
}

export class NotFoundError extends APIError {
  constructor(resource: string) {
    super(`${resource} not found`, 404, 'NOT_FOUND')
  }
}

export class UnauthorizedError extends APIError {
  constructor(message = 'Unauthorized') {
    super(message, 401, 'UNAUTHORIZED')
  }
}
```

### Error Handler Middleware

```typescript
// lib/error-handler.ts
import { NextRequest, NextResponse } from 'next/server'
import { APIError } from './errors'

export function handleApiError(error: unknown): NextResponse {
  if (error instanceof APIError) {
    return NextResponse.json(
      {
        error: error.message,
        code: error.code,
      },
      { status: error.statusCode, headers: getCorsHeaders() }
    )
  }

  console.error('Unexpected error:', error)
  return NextResponse.json(
    { error: 'Internal server error' },
    { status: 500, headers: getCorsHeaders() }
  )
}
```

## Request Validation

### With Zod

```typescript
import { z } from 'zod'

const CreateTodoSchema = z.object({
  title: z.string().min(1).max(200),
  description: z.string().max(1000).optional(),
})

const UpdateTodoSchema = z.object({
  title: z.string().min(1).max(200).optional(),
  description: z.string().max(1000).optional(),
  completed: z.boolean().optional(),
})

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    const validated = CreateTodoSchema.parse(body)
    
    const todo = await todoRepository.create(validated)
    return NextResponse.json({ todo }, {
      status: 201,
      headers: getCorsHeaders(),
    })
  } catch (error) {
    if (error instanceof z.ZodError) {
      return NextResponse.json(
        {
          error: 'Validation error',
          details: error.errors,
        },
        { status: 400, headers: getCorsHeaders() }
      )
    }
    return handleApiError(error)
  }
}
```

## Authentication

### Protected Route

```typescript
import { NextRequest, NextResponse } from 'next/server'
import { verifyToken } from '@/lib/auth'

export async function GET(request: NextRequest) {
  try {
    // Get token from header
    const authHeader = request.headers.get('authorization')
    if (!authHeader?.startsWith('Bearer ')) {
      return NextResponse.json(
        { error: 'Missing token' },
        { status: 401, headers: getCorsHeaders() }
      )
    }

    const token = authHeader.substring(7)
    const user = await verifyToken(token)

    if (!user) {
      return NextResponse.json(
        { error: 'Invalid token' },
        { status: 401, headers: getCorsHeaders() }
      )
    }

    // Fetch user-specific data
    const todos = await todoRepository.getByUserId(user.id)
    return NextResponse.json({ todos }, { headers: getCorsHeaders() })
  } catch (error) {
    return handleApiError(error)
  }
}
```

## Rate Limiting

```typescript
import { Ratelimit } from '@upstash/ratelimit'
import { Redis } from '@upstash/redis'

const ratelimit = new Ratelimit({
  redis: Redis.fromEnv(),
  limiter: Ratelimit.slidingWindow(10, '1 m'), // 10 requests per minute
})

export async function POST(request: NextRequest) {
  try {
    // Get IP address
    const ip = request.ip ?? '127.0.0.1'
    
    const { success, limit, reset, remaining } = await ratelimit.limit(ip)

    if (!success) {
      return NextResponse.json(
        { error: 'Rate limit exceeded' },
        {
          status: 429,
          headers: {
            ...getCorsHeaders(),
            'X-RateLimit-Limit': String(limit),
            'X-RateLimit-Remaining': String(remaining),
            'X-RateLimit-Reset': String(reset),
          },
        }
      )
    }

    // ... handle request
  } catch (error) {
    return handleApiError(error)
  }
}
```

## Pagination

```typescript
export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url)
    const page = parseInt(searchParams.get('page') ?? '1')
    const limit = parseInt(searchParams.get('limit') ?? '10')

    const skip = (page - 1) * limit

    const [todos, total] = await Promise.all([
      prisma.todo.findMany({
        skip,
        take: limit,
        orderBy: { createdAt: 'desc' },
      }),
      prisma.todo.count(),
    ])

    return NextResponse.json({
      todos,
      pagination: {
        page,
        limit,
        total,
        totalPages: Math.ceil(total / limit),
      },
    }, { headers: getCorsHeaders() })
  } catch (error) {
    return handleApiError(error)
  }
}
```

## File Upload

```typescript
export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData()
    const file = formData.get('file') as File

    if (!file) {
      return NextResponse.json(
        { error: 'No file provided' },
        { status: 400, headers: getCorsHeaders() }
      )
    }

    // Validate file type
    const allowedTypes = ['image/jpeg', 'image/png', 'image/webp']
    if (!allowedTypes.includes(file.type)) {
      return NextResponse.json(
        { error: 'Invalid file type' },
        { status: 400, headers: getCorsHeaders() }
      )
    }

    // Upload to storage (S3, Cloudinary, etc.)
    const url = await uploadFile(file)

    return NextResponse.json({ url }, {
      status: 201,
      headers: getCorsHeaders(),
    })
  } catch (error) {
    return handleApiError(error)
  }
}
```

## Best Practices

1. **Always include CORS headers** for cross-platform API access
2. **Validate input** before processing
3. **Handle errors** gracefully with proper status codes
4. **Use TypeScript** for type safety
5. **Implement rate limiting** for public APIs
6. **Add authentication** for protected routes
7. **Log errors** for debugging
8. **Return consistent response formats**
9. **Use proper HTTP status codes**
10. **Implement pagination** for list endpoints
