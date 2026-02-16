# Clean Architecture Patterns

Best practices and patterns for implementing clean architecture in TypeScript/React Native projects.

## Core Principles

### 1. Dependency Rule

Dependencies can only point inward:
```
Presentation -> Domain <- Data
```

Domain layer knows nothing about:
- Frameworks (React, React Native, Next.js)
- UI libraries
- Database implementations
- External APIs

### 2. Layer Responsibilities

**Domain Layer:**
- Business entities with behavior
- Use cases (application logic)
- Repository interfaces (contracts)
- Input/output DTOs

**Data Layer:**
- Repository implementations
- Data sources (API, local storage, database)
- API DTOs
- Data mapping

**Presentation Layer:**
- UI components
- State management
- User interactions
- View models (optional)

## Entity Design Patterns

### Rich Entities

Entities should encapsulate business logic:

```typescript
// Good: Entity with business logic
export class OrderEntity {
  constructor(
    public id: string,
    public items: OrderItem[],
    public status: OrderStatus,
    public totalAmount: number,
    public createdAt: Date
  ) {}

  addItem(item: OrderItem): void {
    this.items.push(item)
    this.recalculateTotal()
  }

  removeItem(itemId: string): void {
    this.items = this.items.filter(item => item.id !== itemId)
    this.recalculateTotal()
  }

  applyDiscount(percentage: number): void {
    if (percentage < 0 || percentage > 100) {
      throw new Error('Invalid discount percentage')
    }
    this.totalAmount = this.totalAmount * (1 - percentage / 100)
  }

  canBeCancelled(): boolean {
    return this.status === 'pending' || this.status === 'processing'
  }

  private recalculateTotal(): void {
    this.totalAmount = this.items.reduce(
      (sum, item) => sum + item.price * item.quantity,
      0
    )
  }
}
```

### Entity Validation

Validate invariants in constructor and methods:

```typescript
export class EmailEntity {
  constructor(public readonly value: string) {
    if (!this.isValidEmail(value)) {
      throw new Error('Invalid email format')
    }
  }

  private isValidEmail(email: string): boolean {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)
  }

  getDomain(): string {
    return this.value.split('@')[1]
  }
}
```

### Value Objects

Use value objects for concepts without identity:

```typescript
export class Money {
  constructor(
    public readonly amount: number,
    public readonly currency: string
  ) {
    if (amount < 0) {
      throw new Error('Amount cannot be negative')
    }
  }

  add(other: Money): Money {
    if (this.currency !== other.currency) {
      throw new Error('Cannot add different currencies')
    }
    return new Money(this.amount + other.amount, this.currency)
  }

  equals(other: Money): boolean {
    return this.amount === other.amount && this.currency === other.currency
  }
}
```

## Repository Pattern

### Repository Interface

```typescript
// domain/repositories/user.repository.interface.ts
export interface IUserRepository {
  findById(id: string): Promise<UserEntity | null>
  findByEmail(email: string): Promise<UserEntity | null>
  findAll(options?: PaginationOptions): Promise<UserEntity[]>
  create(user: CreateUserDTO): Promise<UserEntity>
  update(id: string, user: UpdateUserDTO): Promise<UserEntity>
  delete(id: string): Promise<void>
  exists(email: string): Promise<boolean>
}
```

### Repository Implementation

```typescript
// data/repositories/user.repository.impl.ts
export class UserRepositoryImpl implements IUserRepository {
  constructor(
    private dataSource: IUserDataSource,
    private mapper: UserMapper
  ) {}

  async findById(id: string): Promise<UserEntity | null> {
    const userDTO = await this.dataSource.findById(id)
    if (!userDTO) return null
    return this.mapper.toEntity(userDTO)
  }

  async findByEmail(email: string): Promise<UserEntity | null> {
    const userDTO = await this.dataSource.findByEmail(email)
    if (!userDTO) return null
    return this.mapper.toEntity(userDTO)
  }

  async create(userData: CreateUserDTO): Promise<UserEntity> {
    // Business validation
    const exists = await this.exists(userData.email)
    if (exists) {
      throw new Error('User with this email already exists')
    }

    const userDTO = await this.dataSource.create(userData)
    return this.mapper.toEntity(userDTO)
  }
}
```

### Repository with Multiple Data Sources

```typescript
export class UserRepositoryImpl implements IUserRepository {
  constructor(
    private apiDataSource: IUserAPIDataSource,
    localDataSource: IUserLocalDataSource,
    private cacheStrategy: CacheStrategy
  ) {}

  async findById(id: string): Promise<UserEntity | null> {
    // Try cache first
    if (this.cacheStrategy.shouldUseCache(id)) {
      const cached = await this.localDataSource.findById(id)
      if (cached) return this.mapper.toEntity(cached)
    }

    // Fetch from API
    const userDTO = await this.apiDataSource.findById(id)
    if (!userDTO) return null

    // Update cache
    await this.localDataSource.save(userDTO)

    return this.mapper.toEntity(userDTO)
  }
}
```

## Use Case Patterns

### Single Responsibility Use Cases

Each use case does one thing:

```typescript
// Good: Single responsibility
export class CreateOrderUseCase {
  constructor(
    private orderRepository: IOrderRepository,
    private inventoryService: IInventoryService,
    private notificationService: INotificationService
  ) {}

  async execute(input: CreateOrderInput): Promise<OrderEntity> {
    // Check inventory
    const available = await this.inventoryService.checkAvailability(input.items)
    if (!available) {
      throw new Error('Some items are out of stock')
    }

    // Create order
    const order = await this.orderRepository.create(input)

    // Reserve inventory
    await this.inventoryService.reserveItems(input.items)

    // Send notification
    await this.notificationService.sendOrderConfirmation(order)

    return order
  }
}
```

### Use Case with Transaction

```typescript
export class TransferMoneyUseCase {
  constructor(
    private accountRepository: IAccountRepository,
    private transactionManager: ITransactionManager
  ) {}

  async execute(input: TransferInput): Promise<void> {
    await this.transactionManager.runInTransaction(async () => {
      const fromAccount = await this.accountRepository.findById(input.fromAccountId)
      const toAccount = await this.accountRepository.findById(input.toAccountId)

      if (!fromAccount || !toAccount) {
        throw new Error('Account not found')
      }

      fromAccount.withdraw(input.amount)
      toAccount.deposit(input.amount)

      await this.accountRepository.update(fromAccount)
      await this.accountRepository.update(toAccount)
    })
  }
}
```

## DTO Patterns

### Input DTOs

```typescript
// domain/dtos/create-user.input.dto.ts
export interface CreateUserInputDTO {
  email: string
  password: string
  firstName: string
  lastName: string
  phone?: string
}

// Validation can be added with zod
import { z } from 'zod'

export const CreateUserSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8),
  firstName: z.string().min(1),
  lastName: z.string().min(1),
  phone: z.string().optional(),
})

export type CreateUserInputDTO = z.infer<typeof CreateUserSchema>
```

### API DTOs

```typescript
// data/dtos/user.api.dto.ts
export interface UserAPIResponse {
  id: string
  email: string
  first_name: string
  last_name: string
  phone_number: string | null
  created_at: string
  updated_at: string
}

export interface CreateUserAPIRequest {
  email: string
  password: string
  first_name: string
  last_name: string
  phone_number?: string
}
```

## Data Mapping

### Entity to DTO Mapping

```typescript
// data/mappers/user.mapper.ts
export class UserMapper {
  toEntity(dto: UserAPIResponse): UserEntity {
    return new UserEntity(
      dto.id,
      dto.email,
      dto.first_name,
      dto.last_name,
      dto.phone_number || undefined,
      new Date(dto.created_at),
      new Date(dto.updated_at)
    )
  }

  toDTO(entity: UserEntity): UserAPIResponse {
    return {
      id: entity.id,
      email: entity.email,
      first_name: entity.firstName,
      last_name: entity.lastName,
      phone_number: entity.phone || null,
      created_at: entity.createdAt.toISOString(),
      updated_at: entity.updatedAt.toISOString(),
    }
  }

  toCreateDTO(input: CreateUserInputDTO): CreateUserAPIRequest {
    return {
      email: input.email,
      password: input.password,
      first_name: input.firstName,
      last_name: input.lastName,
      phone_number: input.phone,
    }
  }
}
```

## Error Handling

### Domain Errors

```typescript
// domain/errors/domain.error.ts
export abstract class DomainError extends Error {
  abstract readonly code: string
  abstract readonly statusCode: number

  constructor(message: string) {
    super(message)
    this.name = this.constructor.name
  }
}

export class ValidationError extends DomainError {
  readonly code = 'VALIDATION_ERROR'
  readonly statusCode = 400

  constructor(
    message: string,
    public readonly fields: Record<string, string[]>
  ) {
    super(message)
  }
}

export class NotFoundError extends DomainError {
  readonly code = 'NOT_FOUND'
  readonly statusCode = 404
}

export class UnauthorizedError extends DomainError {
  readonly code = 'UNAUTHORIZED'
  readonly statusCode = 401
}
```

### Error Handling in Use Cases

```typescript
export class CreateUserUseCase {
  async execute(input: CreateUserInputDTO): Promise<UserEntity> {
    try {
      // Validate input
      const result = CreateUserSchema.safeParse(input)
      if (!result.success) {
        throw new ValidationError(
          'Invalid input',
          result.error.flatten().fieldErrors
        )
      }

      // Check if user exists
      const exists = await this.userRepository.exists(input.email)
      if (exists) {
        throw new ValidationError('Email already registered', {
          email: ['This email is already in use'],
        })
      }

      // Create user
      return await this.userRepository.create(input)
    } catch (error) {
      if (error instanceof DomainError) {
        throw error
      }
      throw new Error('Failed to create user')
    }
  }
}
```

## Testing Patterns

### Unit Testing Use Cases

```typescript
// domain/use-cases/create-user.use-case.test.ts
describe('CreateUserUseCase', () => {
  let useCase: CreateUserUseCase
  let mockRepository: jest.Mocked<IUserRepository>

  beforeEach(() => {
    mockRepository = {
      create: jest.fn(),
      exists: jest.fn(),
    } as any

    useCase = new CreateUserUseCase(mockRepository)
  })

  it('should create user successfully', async () => {
    const input = {
      email: 'test@example.com',
      password: 'password123',
      firstName: 'John',
      lastName: 'Doe',
    }

    mockRepository.exists.mockResolvedValue(false)
    mockRepository.create.mockResolvedValue(
      new UserEntity('1', input.email, input.firstName, input.lastName)
    )

    const result = await useCase.execute(input)

    expect(result.email).toBe(input.email)
    expect(mockRepository.create).toHaveBeenCalledWith(input)
  })

  it('should throw error if email exists', async () => {
    mockRepository.exists.mockResolvedValue(true)

    await expect(
      useCase.execute({
        email: 'existing@example.com',
        password: 'password123',
        firstName: 'John',
        lastName: 'Doe',
      })
    ).rejects.toThrow(ValidationError)
  })
})
```

### Testing Entities

```typescript
// domain/entities/order.entity.test.ts
describe('OrderEntity', () => {
  it('should calculate total correctly', () => {
    const order = new OrderEntity('1', [
      { id: '1', price: 10, quantity: 2 },
      { id: '2', price: 5, quantity: 3 },
    ], 'pending', 0, new Date())

    order.addItem({ id: '3', price: 20, quantity: 1 })

    expect(order.totalAmount).toBe(55)
  })

  it('should not apply invalid discount', () => {
    const order = new OrderEntity('1', [], 'pending', 100, new Date())

    expect(() => order.applyDiscount(150)).toThrow('Invalid discount percentage')
  })
})
```

## Common Anti-Patterns

### 1. Anemic Domain Model

❌ **Bad:** Entity is just a data bag
```typescript
export class UserEntity {
  id: string
  email: string
  // Just getters/setters, no behavior
}
```

✅ **Good:** Entity encapsulates business logic
```typescript
export class UserEntity {
  constructor(
    public id: string,
    public email: string,
    private passwordHash: string
  ) {}

  verifyPassword(password: string): boolean {
    return bcrypt.compareSync(password, this.passwordHash)
  }

  changePassword(newPassword: string): void {
    this.passwordHash = bcrypt.hashSync(newPassword, 10)
    this.updatedAt = new Date()
  }
}
```

### 2. Leaky Abstractions

❌ **Bad:** Repository returns API response directly
```typescript
async getUser(id: string): Promise<AxiosResponse<UserAPIResponse>> {
  return this.httpClient.get(`/users/${id}`)
}
```

✅ **Good:** Repository returns domain entity
```typescript
async getUser(id: string): Promise<UserEntity | null> {
  const response = await this.httpClient.get<UserAPIResponse>(`/users/${id}`)
  return this.mapper.toEntity(response.data)
}
```

### 3. Business Logic in Repository

❌ **Bad:** Repository contains business rules
```typescript
async createOrder(input: CreateOrderDTO): Promise<OrderEntity> {
  // Business logic doesn't belong here
  if (input.items.length === 0) {
    throw new Error('Order must have items')
  }
  // ...
}
```

✅ **Good:** Business logic in use case
```typescript
// Use case validates business rules
async execute(input: CreateOrderInput): Promise<OrderEntity> {
  if (input.items.length === 0) {
    throw new ValidationError('Order must have at least one item')
  }
  return this.orderRepository.create(input)
}
```

### 4. Direct Framework Dependencies

❌ **Bad:** Domain depends on React Native
```typescript
// domain/entities/todo.entity.ts
import { AsyncStorage } from 'react-native'

export class TodoEntity {
  async save(): Promise<void> {
    await AsyncStorage.setItem(this.id, JSON.stringify(this))
  }
}
```

✅ **Good:** Framework dependencies only in data layer
```typescript
// data/datasources/todo.local.datasource.ts
import AsyncStorage from '@react-native-async-storage/async-storage'

export class TodoLocalDataSource implements ITodoDataSource {
  async save(todo: TodoEntity): Promise<void> {
    await AsyncStorage.setItem(todo.id, JSON.stringify(todo.toDTO()))
  }
}
```
