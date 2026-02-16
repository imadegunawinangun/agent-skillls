#!/usr/bin/env python3
"""
Generate a complete clean architecture feature for Solito projects.
Usage:
    python3 generate_feature.py <feature-name> [--crud] [--with-api] [--with-local]

Example:
    python3 generate_feature.py task --crud --with-api --with-local
"""

import argparse
import os
import sys
from pathlib import Path


def to_pascal_case(name: str) -> str:
    """Convert snake_case or kebab-case to PascalCase."""
    return ''.join(word.capitalize() for word in name.replace('-', '_').split('_'))


def to_camel_case(name: str) -> str:
    """Convert snake_case or kebab-case to camelCase."""
    pascal = to_pascal_case(name)
    return pascal[0].lower() + pascal[1:] if pascal else ''


def create_entity(feature_name: str, feature_path: Path) -> None:
    """Create domain entity file."""
    pascal = to_pascal_case(feature_name)
    content = f"""export class {pascal}Entity {{
  constructor(
    public id: string,
    public title: string,
    public description?: string,
    public completed: boolean = false,
    public createdAt: string = new Date().toISOString(),
    public updatedAt: string = new Date().toISOString()
  ) {{}}

  toDTO(): {pascal}DTO {{
    return {{
      id: this.id,
      title: this.title,
      description: this.description,
      completed: this.completed,
      createdAt: this.createdAt,
      updatedAt: this.updatedAt,
    }}
  }}

  markAsCompleted(): void {{
    this.completed = true
    this.updatedAt = new Date().toISOString()
  }}

  markAsIncomplete(): void {{
    this.completed = false
    this.updatedAt = new Date().toISOString()
  }}

  updateTitle(newTitle: string): void {{
    this.title = newTitle
    this.updatedAt = new Date().toISOString()
  }}

  updateDescription(newDescription: string): void {{
    this.description = newDescription
    this.updatedAt = new Date().toISOString()
  }}
}}

export interface {pascal}DTO {{
  id: string
  title: string
  description?: string
  completed: boolean
  createdAt: string
  updatedAt: string
}}
"""
    
    entity_dir = feature_path / 'domain' / 'entities'
    entity_dir.mkdir(parents=True, exist_ok=True)
    
    with open(entity_dir / f'{feature_name}.entity.ts', 'w') as f:
        f.write(content)
    
    print(f"Created: {entity_dir / f'{feature_name}.entity.ts'}")


def create_repository_interface(feature_name: str, feature_path: Path) -> None:
    """Create repository interface."""
    pascal = to_pascal_case(feature_name)
    content = f"""import {{ {pascal}Entity }} from '../entities/{feature_name}.entity'
import {{ Create{pascal}InputDTO, Update{pascal}InputDTO }} from '../dtos/{feature_name}.input.dto'

export interface I{pascal}Repository {{
  getAll(): Promise<{pascal}Entity[]>
  getById(id: string): Promise<{pascal}Entity | null>
  create(input: Create{pascal}InputDTO): Promise<{pascal}Entity>
  update(input: Update{pascal}InputDTO): Promise<{pascal}Entity>
  delete(id: string): Promise<void>
}}
"""
    
    repo_dir = feature_path / 'domain' / 'repositories'
    repo_dir.mkdir(parents=True, exist_ok=True)
    
    with open(repo_dir / f'{feature_name}.repository.interface.ts', 'w') as f:
        f.write(content)
    
    print(f"Created: {repo_dir / f'{feature_name}.repository.interface.ts'}")


def create_input_dtos(feature_name: str, feature_path: Path) -> None:
    """Create input DTOs."""
    pascal = to_pascal_case(feature_name)
    content = f"""export interface Create{pascal}InputDTO {{
  title: string
  description?: string
}}

export interface Update{pascal}InputDTO {{
  id: string
  title?: string
  description?: string
  completed?: boolean
}}
"""
    
    dto_dir = feature_path / 'domain' / 'dtos'
    dto_dir.mkdir(parents=True, exist_ok=True)
    
    with open(dto_dir / f'{feature_name}.input.dto.ts', 'w') as f:
        f.write(content)
    
    print(f"Created: {dto_dir / f'{feature_name}.input.dto.ts'}")


def create_api_dtos(feature_name: str, feature_path: Path) -> None:
    """Create API DTOs."""
    pascal = to_pascal_case(feature_name)
    content = f"""export interface {pascal}APIResponse {{
  id: string
  title: string
  description?: string
  completed: boolean
  createdAt: string
  updatedAt: string
}}

export interface Create{pascal}APIRequest {{
  title: string
  description?: string
}}

export interface Update{pascal}APIRequest {{
  id: string
  title?: string
  description?: string
  completed?: boolean
}}
"""
    
    dto_dir = feature_path / 'data' / 'dtos'
    dto_dir.mkdir(parents=True, exist_ok=True)
    
    with open(dto_dir / f'{feature_name}.api.dto.ts', 'w') as f:
        f.write(content)
    
    print(f"Created: {dto_dir / f'{feature_name}.api.dto.ts'}")


def create_datasource_interface(feature_name: str, feature_path: Path) -> None:
    """Create datasource interface."""
    pascal = to_pascal_case(feature_name)
    content = f"""import {{ {pascal}APIResponse, Create{pascal}APIRequest, Update{pascal}APIRequest }} from '../dtos/{feature_name}.api.dto'

export interface I{pascal}DataSource {{
  getAll(): Promise<{pascal}APIResponse[]>
  getById(id: string): Promise<{pascal}APIResponse | null>
  create(input: Create{pascal}APIRequest): Promise<{pascal}APIResponse>
  update(input: Update{pascal}APIRequest): Promise<{pascal}APIResponse>
  delete(id: string): Promise<void>
}}
"""
    
    ds_dir = feature_path / 'data' / 'datasources'
    ds_dir.mkdir(parents=True, exist_ok=True)
    
    with open(ds_dir / f'{feature_name}.interface.datasource.ts', 'w') as f:
        f.write(content)
    
    print(f"Created: {ds_dir / f'{feature_name}.interface.datasource.ts'}")


def create_api_datasource(feature_name: str, feature_path: Path) -> None:
    """Create API datasource implementation."""
    pascal = to_pascal_case(feature_name)
    content = f"""import {{ {pascal}APIResponse, Create{pascal}APIRequest, Update{pascal}APIRequest }} from '../dtos/{feature_name}.api.dto'
import {{ I{pascal}DataSource }} from './{feature_name}.interface.datasource'

export class {pascal}APIDataSource implements I{pascal}DataSource {{
  private static instance: {pascal}APIDataSource
  private apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3000/api'

  private constructor() {{}}

  static getInstance(): {pascal}APIDataSource {{
    if (!{pascal}APIDataSource.instance) {{
      {pascal}APIDataSource.instance = new {pascal}APIDataSource()
    }}
    return {pascal}APIDataSource.instance
  }}

  private async request<T>(endpoint: string, options?: RequestInit): Promise<T> {{
    const response = await fetch(`${{this.apiUrl}}${{endpoint}}`, {{
      ...options,
      headers: {{
        'Content-Type': 'application/json',
        ...options?.headers,
      }},
    }})

    if (!response.ok) {{
      const error = await response.json().catch(() => ({{ error: 'Unknown error' }}))
      throw new Error(error.error || 'Request failed')
    }}

    return response.json()
  }}

  async getAll(): Promise<{pascal}APIResponse[]> {{
    return this.request<{pascal}APIResponse[]>('/{feature_name}s')
  }}

  async getById(id: string): Promise<{pascal}APIResponse | null> {{
    try {{
      return this.request<{pascal}APIResponse>(`/{feature_name}s/${{id}}`)
    }} catch {{
      return null
    }}
  }}

  async create(input: Create{pascal}APIRequest): Promise<{pascal}APIResponse> {{
    return this.request<{pascal}APIResponse>('/{feature_name}s', {{
      method: 'POST',
      body: JSON.stringify(input),
    }})
  }}

  async update(input: Update{pascal}APIRequest): Promise<{pascal}APIResponse> {{
    return this.request<{pascal}APIResponse>(`/{feature_name}s/${{input.id}}`, {{
      method: 'PUT',
      body: JSON.stringify(input),
    }})
  }}

  async delete(id: string): Promise<void> {{
    await this.request<void>(`/{feature_name}s/${{id}}`, {{ method: 'DELETE' }})
  }}
}}
"""
    
    ds_dir = feature_path / 'data' / 'datasources'
    
    with open(ds_dir / f'{feature_name}.api.datasource.ts', 'w') as f:
        f.write(content)
    
    print(f"Created: {ds_dir / f'{feature_name}.api.datasource.ts'}")


def create_local_datasource(feature_name: str, feature_path: Path) -> None:
    """Create local storage datasource."""
    pascal = to_pascal_case(feature_name)
    content = f"""import {{ {pascal}APIResponse, Create{pascal}APIRequest, Update{pascal}APIRequest }} from '../dtos/{feature_name}.api.dto'
import {{ I{pascal}DataSource }} from './{feature_name}.interface.datasource'

export class {pascal}LocalDataSource implements I{pascal}DataSource {{
  private static instance: {pascal}LocalDataSource
  private STORAGE_KEY = 'solito_{feature_name}s'

  private constructor() {{}}

  static getInstance(): {pascal}LocalDataSource {{
    if (!{pascal}LocalDataSource.instance) {{
      {pascal}LocalDataSource.instance = new {pascal}LocalDataSource()
    }}
    return {pascal}LocalDataSource.instance
  }}

  private getItems(): {pascal}APIResponse[] {{
    if (typeof window === 'undefined') return []
    try {{
      const data = localStorage.getItem(this.STORAGE_KEY)
      return data ? JSON.parse(data) : []
    }} catch (error) {{
      console.error('Failed to get from localStorage:', error)
      return []
    }}
  }}

  private saveItems(items: {pascal}APIResponse[]): void {{
    if (typeof window === 'undefined') return
    try {{
      localStorage.setItem(this.STORAGE_KEY, JSON.stringify(items))
    }} catch (error) {{
      console.error('Failed to save to localStorage:', error)
    }}
  }}

  async getAll(): Promise<{pascal}APIResponse[]> {{
    return this.getItems()
  }}

  async getById(id: string): Promise<{pascal}APIResponse | null> {{
    const items = this.getItems()
    return items.find((item) => item.id === id) || null
  }}

  async create(input: Create{pascal}APIRequest): Promise<{pascal}APIResponse> {{
    const items = this.getItems()
    const newItem: {pascal}APIResponse = {{
      id: typeof crypto !== 'undefined' && crypto.randomUUID
        ? crypto.randomUUID()
        : Math.random().toString(36).substring(2, 11),
      title: input.title,
      description: input.description,
      completed: false,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    }}

    items.push(newItem)
    this.saveItems(items)
    return newItem
  }}

  async update(input: Update{pascal}APIRequest): Promise<{pascal}APIResponse> {{
    const items = this.getItems()
    const index = items.findIndex((item) => item.id === input.id)
    if (index === -1) {{
      throw new Error('{pascal} not found')
    }}

    const existing = items[index]!
    const updated: {pascal}APIResponse = {{
      ...existing,
      ...input,
      title: input.title ?? existing.title,
      completed: input.completed ?? existing.completed,
      updatedAt: new Date().toISOString(),
    }}

    items[index] = updated
    this.saveItems(items)
    return updated
  }}

  async delete(id: string): Promise<void> {{
    const items = this.getItems()
    const filtered = items.filter((item) => item.id !== id)
    this.saveItems(filtered)
  }}
}}
"""
    
    ds_dir = feature_path / 'data' / 'datasources'
    
    with open(ds_dir / f'{feature_name}.local.datasource.ts', 'w') as f:
        f.write(content)
    
    print(f"Created: {ds_dir / f'{feature_name}.local.datasource.ts'}")


def create_repository_impl(feature_name: str, feature_path: Path) -> None:
    """Create repository implementation."""
    pascal = to_pascal_case(feature_name)
    camel = to_camel_case(feature_name)
    
    content = f"""import {{ {pascal}Entity }} from '../../domain/entities/{feature_name}.entity'
import {{ I{pascal}Repository }} from '../../domain/repositories/{feature_name}.repository.interface'
import {{ {pascal}APIDataSource }} from '../datasources/{feature_name}.api.datasource'
import {{ I{pascal}DataSource }} from '../datasources/{feature_name}.interface.datasource'

export class {pascal}RepositoryImpl implements I{pascal}Repository {{
  private static instance: {pascal}RepositoryImpl
  private {camel}DataSource: I{pascal}DataSource

  private constructor() {{
    this.{camel}DataSource = {pascal}APIDataSource.getInstance()
  }}

  static getInstance(): {pascal}RepositoryImpl {{
    if (!{pascal}RepositoryImpl.instance) {{
      {pascal}RepositoryImpl.instance = new {pascal}RepositoryImpl()
    }}
    return {pascal}RepositoryImpl.instance
  }}

  async getAll(): Promise<{pascal}Entity[]> {{
    const apiItems = await this.{camel}DataSource.getAll()
    return apiItems.map((apiItem) => this.apiItemToEntity(apiItem))
  }}

  async getById(id: string): Promise<{pascal}Entity | null> {{
    const apiItem = await this.{camel}DataSource.getById(id)
    if (!apiItem) return null
    return this.apiItemToEntity(apiItem)
  }}

  async create(input: {{ title: string; description?: string }}): Promise<{pascal}Entity> {{
    const apiItem = await this.{camel}DataSource.create({{
      title: input.title,
      description: input.description,
    }})
    return this.apiItemToEntity(apiItem)
  }}

  async update(input: {{ id: string; title?: string; description?: string; completed?: boolean }}): Promise<{pascal}Entity> {{
    const apiItem = await this.{camel}DataSource.update({{
      id: input.id,
      title: input.title,
      description: input.description,
      completed: input.completed,
    }})
    return this.apiItemToEntity(apiItem)
  }}

  async delete(id: string): Promise<void> {{
    await this.{camel}DataSource.delete(id)
  }}

  private apiItemToEntity(apiItem: {{ id: string; title: string; description?: string; completed: boolean; createdAt: string; updatedAt: string }}): {pascal}Entity {{
    return new {pascal}Entity(
      apiItem.id,
      apiItem.title,
      apiItem.description,
      apiItem.completed,
      apiItem.createdAt,
      apiItem.updatedAt
    )
  }}
}}
"""
    
    repo_dir = feature_path / 'data' / 'repositories'
    repo_dir.mkdir(parents=True, exist_ok=True)
    
    with open(repo_dir / f'{feature_name}.repository.impl.ts', 'w') as f:
        f.write(content)
    
    print(f"Created: {repo_dir / f'{feature_name}.repository.impl.ts'}")


def create_use_cases(feature_name: str, feature_path: Path) -> None:
    """Create use cases."""
    pascal = to_pascal_case(feature_name)
    camel = to_camel_case(feature_name)
    
    content = f"""import {{ {pascal}Entity }} from '../entities/{feature_name}.entity'
import {{ I{pascal}Repository }} from '../repositories/{feature_name}.repository.interface'
import {{ Create{pascal}InputDTO, Update{pascal}InputDTO }} from '../dtos/{feature_name}.input.dto'

export class GetAll{pascal}sUseCase {{
  constructor(private {camel}Repository: I{pascal}Repository) {{}}

  async execute(): Promise<{pascal}Entity[]> {{
    return this.{camel}Repository.getAll()
  }}
}}

export class Get{pascal}ByIdUseCase {{
  constructor(private {camel}Repository: I{pascal}Repository) {{}}

  async execute(id: string): Promise<{pascal}Entity | null> {{
    return this.{camel}Repository.getById(id)
  }}
}}

export class Create{pascal}UseCase {{
  constructor(private {camel}Repository: I{pascal}Repository) {{}}

  async execute(input: Create{pascal}InputDTO): Promise<{pascal}Entity> {{
    return this.{camel}Repository.create(input)
  }}
}}

export class Update{pascal}UseCase {{
  constructor(private {camel}Repository: I{pascal}Repository) {{}}

  async execute(input: Update{pascal}InputDTO): Promise<{pascal}Entity> {{
    return this.{camel}Repository.update(input)
  }}
}}

export class Delete{pascal}UseCase {{
  constructor(private {camel}Repository: I{pascal}Repository) {{}}

  async execute(id: string): Promise<void> {{
    return this.{camel}Repository.delete(id)
  }}
}}
"""
    
    uc_dir = feature_path / 'domain' / 'use-cases'
    uc_dir.mkdir(parents=True, exist_ok=True)
    
    with open(uc_dir / f'{feature_name}.use-cases.ts', 'w') as f:
        f.write(content)
    
    print(f"Created: {uc_dir / f'{feature_name}.use-cases.ts'}")


def create_screen(feature_name: str, feature_path: Path) -> None:
    """Create main screen component."""
    pascal = to_pascal_case(feature_name)
    camel = to_camel_case(feature_name)
    
    # Build screen content with proper string concatenation to avoid f-string issues
    lines = [
        "'use client'",
        "",
        "import { useState, useEffect } from 'react'",
        "import {",
        "  View,",
        "  Text,",
        "  ScrollView,",
        "  TouchableOpacity,",
        "  StyleSheet,",
        "  KeyboardAvoidingView,",
        "  Platform,",
        "  Alert,",
        "  TextInput,",
        "} from 'react-native'",
        f"import {{ {pascal}Entity }} from './domain/entities/{feature_name}.entity'",
        f"import {{ {pascal}RepositoryImpl }} from './data/repositories/{feature_name}.repository.impl'",
        "import {",
        f"  GetAll{pascal}sUseCase,",
        f"  Create{pascal}UseCase,",
        f"  Update{pascal}UseCase,",
        f"  Delete{pascal}UseCase,",
        f"}} from './domain/use-cases/{feature_name}.use-cases'",
        "import { colors, spacing, fontSizes, borderRadius } from '../../design/tokens'",
        "",
        f"export function {pascal}Screen() {{",
        f"  const [{camel}s, set{camel}s] = useState<{pascal}Entity[]>([])",
        "  const [title, setTitle] = useState('')",
        "  const [description, setDescription] = useState('')",
        "  const [loading, setLoading] = useState(true)",
        "  const [error, setError] = useState<string | null>(null)",
        "  const [isSubmitting, setIsSubmitting] = useState(false)",
        "",
        f"  const {camel}Repository = {pascal}RepositoryImpl.getInstance()",
        "",
        f"  const load{pascal}s = async () => {{",
        "    try {",
        "      setLoading(true)",
        "      setError(null)",
        f"      const useCase = new GetAll{pascal}sUseCase({camel}Repository)",
        "      const data = await useCase.execute()",
        f"      set{camel}s(data)",
        "    } catch (err: any) {",
        "      setError(err.message)",
        "    } finally {",
        "      setLoading(false)",
        "    }",
        "  }",
        "",
        "  useEffect(() => {",
        f"    load{pascal}s()",
        "  }, [])",
        "",
        f"  const handleCreate{pascal} = async () => {{",
        "    if (!title.trim()) {",
        "      setError('Please enter a title')",
        "      return",
        "    }",
        "",
        "    try {",
        "      setIsSubmitting(true)",
        "      setError(null)",
        f"      const useCase = new Create{pascal}UseCase({camel}Repository)",
        "      await useCase.execute({",
        "        title: title.trim(),",
        "        description: description.trim() || undefined,",
        "      })",
        "      setTitle('')",
        "      setDescription('')",
        f"      await load{pascal}s()",
        "    } catch (err: any) {",
        "      setError(err.message)",
        "    } finally {",
        "      setIsSubmitting(false)",
        "    }",
        "  }",
        "",
        f"  const handleToggle{pascal} = async ({camel}: {pascal}Entity) => {{",
        "    try {",
        "      setError(null)",
        f"      const useCase = new Update{pascal}UseCase({camel}Repository)",
        "      await useCase.execute({",
        f"        id: {camel}.id,",
        f"        completed: !{camel}.completed,",
        "      })",
        f"      await load{pascal}s()",
        "    } catch (err: any) {",
        "      setError(err.message)",
        "    }",
        "  }",
        "",
        f"  const handleDelete{pascal} = async (id: string) => {{",
        "    if (Platform.OS === 'web') {",
        f"      const confirmed = window.confirm('Are you sure you want to delete this {feature_name}?')",
        "      if (!confirmed) return",
        "    } else {",
        "      Alert.alert(",
        f"        'Delete {pascal}',",
        f"        'Are you sure you want to delete this {feature_name}?',",
        "        [",
        "          { text: 'Cancel', style: 'cancel' },",
        "          {",
        "            text: 'Delete',",
        "            style: 'destructive',",
        "            onPress: async () => {",
        "              await performDelete(id)",
        "            },",
        "          },",
        "        ]",
        "      )",
        "      return",
        "    }",
        "",
        "    await performDelete(id)",
        "  }",
        "",
        "  const performDelete = async (id: string) => {",
        "    try {",
        "      setError(null)",
        f"      const useCase = new Delete{pascal}UseCase({camel}Repository)",
        "      await useCase.execute(id)",
        f"      await load{pascal}s()",
        "    } catch (err: any) {",
        "      setError(err.message)",
        "    }",
        "  }",
        "",
        "  const formatDate = (dateString: string) => {",
        "    const date = new Date(dateString)",
        "    return date.toLocaleDateString('id-ID', {",
        "      day: 'numeric',",
        "      month: 'short',",
        "      year: 'numeric',",
        "    })",
        "  }",
        "",
        "  if (loading) {",
        "    return (",
        '      <View style={styles.container}>',
        '        <View style={styles.header}>',
        '          <Text style={styles.title}>Loading...</Text>',
        '        </View>',
        '      </View>',
        "    )",
        "  }",
        "",
        "  return (",
        "    <KeyboardAvoidingView",
        "      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}" ,
        "      style={styles.container}",
        "    >",
        "      <ScrollView",
        "        showsVerticalScrollIndicator={false}",
        "        contentContainerStyle={styles.scrollContent}",
        "      >",
        "        <View style={styles.header}>",
        '          <Text style={styles.title}>' + pascal + ' List</Text>',
        '          <Text style={styles.subtitle}>Manage your ' + feature_name + 's</Text>',
        "        </View>",
        "",
        "        {error && (",
        '          <View style={styles.errorContainer}>',
        "            <Text style={styles.errorText}>{error}</Text>",
        '          </View>',
        "        )}",
        "",
        '        <View style={styles.formContainer}>',
        "          <TextInput",
        '            style={styles.input}',
        '            placeholder="Title"',
        "            value={title}",
        "            onChangeText={setTitle}",
        "          />",
        "          <TextInput",
        '            style={[styles.input, styles.descriptionInput]}',
        '            placeholder="Description (optional)"',
        "            value={description}",
        "            onChangeText={setDescription}",
        "            multiline",
        "            numberOfLines={2}",
        "          />",
        "          <TouchableOpacity",
        '            style={[styles.addButton, isSubmitting && styles.addButtonDisabled]}',
        f"            onPress={{handleCreate{pascal}}}",
        "            disabled={isSubmitting}",
        "          >",
        '            <Text style={styles.addButtonText}>',
        f"              {{isSubmitting ? 'Adding...' : 'Add {pascal}'}}",
        "            </Text>",
        "          </TouchableOpacity>",
        "        </View>",
        "",
        '        <View style={styles.listContainer}>',
        "          <Text style={styles.sectionTitle}>",
        f"            {pascal}s ({camel}s.length)",
        "          </Text>",
        "",
        f"          {{{camel}s.length === 0 ? (",
        f"            <Text style={{styles.emptyText}}>No {feature_name}s yet.</Text>",
        "          ) : (",
        '            <View style={styles.itemList}>',
        f"              {{{camel}s.map(({camel}) => (",
        "                <View",
        f"                  key={{{camel}.id}}",
        "                  style={[",
        "                    styles.item,",
        f"                    {camel}.completed && styles.itemCompleted,",
        "                  ]}",
        "                >",
        "                  <TouchableOpacity",
        '                    style={styles.checkbox}',
        f"                    onPress={{() => handleToggle{pascal}({camel})}}",
        "                  >",
        "                    <Text>",
        f"                      {{{camel}.completed ? '[x]' : '[ ]'}}",
        "                    </Text>",
        "                  </TouchableOpacity>",
        "",
        "                  <TouchableOpacity",
        '                    style={styles.itemContent}',
        f"                    onPress={{() => handleToggle{pascal}({camel})}}",
        "                    activeOpacity={0.7}",
        "                  >",
        "                    <Text",
        "                      style={[",
        "                        styles.itemTitle,",
        f"                        {camel}.completed && styles.itemTitleCompleted,",
        "                      ]}",
        "                      numberOfLines={1}",
        "                    >",
        f"                      {{{camel}.title}}",
        "                    </Text>",
        f"                    {{{camel}.description && (",
        "                      <Text",
        "                        style={[",
        "                          styles.itemDescription,",
        f"                          {camel}.completed && styles.itemDescriptionCompleted,",
        "                        ]}",
        "                        numberOfLines={2}",
        "                      >",
        f"                        {{{camel}.description}}",
        "                      </Text>",
        "                    )}}",
        "                    <Text style={styles.itemDate}>",
        f"                      {{formatDate({camel}.createdAt)}}",
        "                    </Text>",
        "                  </TouchableOpacity>",
        "",
        "                  <TouchableOpacity",
        '                    style={styles.deleteButton}',
        f"                    onPress={{() => handleDelete{pascal}({camel}.id)}}",
        "                    activeOpacity={0.7}",
        "                  >",
        '                    <Text style={styles.deleteButtonText}>Delete</Text>',
        "                  </TouchableOpacity>",
        "                </View>",
        "              ))}}",
        "            </View>",
        "          )}}",
        "        </View>",
        "      </ScrollView>",
        "    </KeyboardAvoidingView>",
        "  )",
        "}}",
        "",
        "const styles = StyleSheet.create({",
        "  container: {",
        "    flex: 1,",
        "    backgroundColor: colors.primary[50],",
        "  },",
        "  scrollContent: {",
        "    padding: spacing.lg,",
        "  },",
        "  header: {",
        "    marginBottom: spacing.lg,",
        "  },",
        "  title: {",
        "    fontSize: fontSizes['3xl'],",
        "    fontWeight: '700',",
        "    color: colors.primary[900],",
        "    marginBottom: spacing.xs,",
        "  },",
        "  subtitle: {",
        "    fontSize: fontSizes.base,",
        "    color: colors.gray[600],",
        "  },",
        "  errorContainer: {",
        "    backgroundColor: colors.error + '15',",
        "    padding: spacing.md,",
        "    borderRadius: borderRadius.md,",
        "    marginBottom: spacing.lg,",
        "    borderWidth: 1,",
        "    borderColor: colors.error + '30',",
        "  },",
        "  errorText: {",
        "    color: colors.error,",
        "    fontSize: fontSizes.sm,",
        "    fontWeight: '500',",
        "  },",
        "  formContainer: {",
        "    backgroundColor: '#fff',",
        "    borderRadius: borderRadius.xl,",
        "    padding: spacing.lg,",
        "    marginBottom: spacing.lg,",
        "    ...Platform.select({",
        "      ios: {",
        "        shadowColor: '#000',",
        "        shadowOffset: { width: 0, height: 2 },",
        "        shadowOpacity: 0.05,",
        "        shadowRadius: 8,",
        "      },",
        "      android: {",
        "        elevation: 2,",
        "      },",
        "      web: {",
        "        boxShadow: '0 2px 8px rgba(0, 0, 0, 0.05)',",
        "      },",
        "    }),",
        "  },",
        "  input: {",
        "    borderWidth: 1,",
        "    borderColor: colors.gray[200],",
        "    borderRadius: borderRadius.md,",
        "    padding: spacing.md,",
        "    marginBottom: spacing.md,",
        "    fontSize: fontSizes.base,",
        "  },",
        "  descriptionInput: {",
        "    height: 80,",
        "    textAlignVertical: 'top',",
        "  },",
        "  addButton: {",
        "    backgroundColor: colors.primary[600],",
        "    padding: spacing.md,",
        "    borderRadius: borderRadius.lg,",
        "    alignItems: 'center',",
        "  },",
        "  addButtonDisabled: {",
        "    opacity: 0.6,",
        "  },",
        "  addButtonText: {",
        "    color: '#fff',",
        "    fontSize: fontSizes.base,",
        "    fontWeight: '600',",
        "  },",
        "  listContainer: {",
        "    flex: 1,",
        "  },",
        "  sectionTitle: {",
        "    fontSize: fontSizes.lg,",
        "    fontWeight: '600',",
        "    color: colors.gray[800],",
        "    marginBottom: spacing.md,",
        "  },",
        "  emptyText: {",
        "    textAlign: 'center',",
        "    color: colors.gray[500],",
        "    fontSize: fontSizes.base,",
        "    marginTop: spacing.xl,",
        "  },",
        "  itemList: {",
        "    gap: spacing.md,",
        "  },",
        "  item: {",
        "    flexDirection: 'row',",
        "    alignItems: 'flex-start',",
        "    backgroundColor: '#fff',",
        "    borderRadius: borderRadius.lg,",
        "    padding: spacing.lg,",
        "    gap: spacing.md,",
        "    ...Platform.select({",
        "      ios: {",
        "        shadowColor: '#000',",
        "        shadowOffset: { width: 0, height: 1 },",
        "        shadowOpacity: 0.05,",
        "        shadowRadius: 4,",
        "      },",
        "      android: {",
        "        elevation: 1,",
        "      },",
        "      web: {",
        "        boxShadow: '0 1px 4px rgba(0, 0, 0, 0.05)',",
        "      },",
        "    }),",
        "  },",
        "  itemCompleted: {",
        "    opacity: 0.8,",
        "    backgroundColor: colors.gray[50],",
        "  },",
        "  checkbox: {",
        "    padding: spacing.sm,",
        "  },",
        "  itemContent: {",
        "    flex: 1,",
        "    gap: spacing.xs,",
        "  },",
        "  itemTitle: {",
        "    fontSize: fontSizes.base,",
        "    fontWeight: '600',",
        "    color: colors.gray[800],",
        "    lineHeight: 24,",
        "  },",
        "  itemTitleCompleted: {",
        "    textDecorationLine: 'line-through',",
        "    color: colors.gray[500],",
        "  },",
        "  itemDescription: {",
        "    fontSize: fontSizes.sm,",
        "    color: colors.gray[600],",
        "    lineHeight: 20,",
        "  },",
        "  itemDescriptionCompleted: {",
        "    textDecorationLine: 'line-through',",
        "    color: colors.gray[400],",
        "  },",
        "  itemDate: {",
        "    fontSize: fontSizes.xs,",
        "    color: colors.gray[400],",
        "    marginTop: spacing.xs,",
        "  },",
        "  deleteButton: {",
        "    padding: spacing.sm,",
        "    backgroundColor: colors.error + '10',",
        "    borderRadius: borderRadius.md,",
        "  },",
        "  deleteButtonText: {",
        "    color: colors.error,",
        "    fontSize: fontSizes.sm,",
        "    fontWeight: '500',",
        "  },",
        "}})",
    ]
    
    content = '\n'.join(lines)
    
    with open(feature_path / 'screen.tsx', 'w') as f:
        f.write(content)
    
    print(f"Created: {feature_path / 'screen.tsx'}")


def create_components_index(feature_name: str, feature_path: Path) -> None:
    """Create components index file."""
    components_dir = feature_path / 'components'
    components_dir.mkdir(parents=True, exist_ok=True)
    
    content = "// Export feature-specific components here\n"
    
    with open(components_dir / 'index.ts', 'w') as f:
        f.write(content)
    
    print(f"Created: {components_dir / 'index.ts'}")


def generate_feature(feature_name: str, options: dict) -> None:
    """Generate complete feature with all layers."""
    # Determine base path
    base_path = Path('packages/app/features')
    
    if not base_path.exists():
        # Try to find it relative to current directory
        base_path = Path.cwd() / 'packages' / 'app' / 'features'
        if not base_path.exists():
            print(f"Error: Could not find packages/app/features directory")
            print(f"Current directory: {Path.cwd()}")
            sys.exit(1)
    
    feature_path = base_path / feature_name
    
    if feature_path.exists():
        print(f"Warning: Feature '{feature_name}' already exists at {feature_path}")
        response = input("Overwrite? (y/N): ")
        if response.lower() != 'y':
            print("Aborted.")
            return
    
    print(f"\nGenerating feature: {feature_name}")
    print(f"Location: {feature_path}\n")
    
    # Create domain layer
    print("=== Domain Layer ===")
    create_entity(feature_name, feature_path)
    create_repository_interface(feature_name, feature_path)
    create_input_dtos(feature_name, feature_path)
    
    # Create data layer
    print("\n=== Data Layer ===")
    create_api_dtos(feature_name, feature_path)
    create_datasource_interface(feature_name, feature_path)
    create_api_datasource(feature_name, feature_path)
    
    if options.get('with_local'):
        create_local_datasource(feature_name, feature_path)
    
    create_repository_impl(feature_name, feature_path)
    
    # Create use cases
    print("\n=== Use Cases ===")
    create_use_cases(feature_name, feature_path)
    
    # Create presentation layer
    print("\n=== Presentation Layer ===")
    create_screen(feature_name, feature_path)
    create_components_index(feature_name, feature_path)
    
    print(f"\nFeature '{feature_name}' generated successfully!")
    print(f"\nNext steps:")
    print(f"1. Add API routes in apps/next/app/api/{feature_name}s/")
    print(f"2. Create web page in apps/next/app/{feature_name}s/page.tsx")
    print(f"3. Add to native navigation in packages/app/navigation/native/index.tsx")


def main():
    parser = argparse.ArgumentParser(
        description='Generate a clean architecture feature for Solito projects'
    )
    parser.add_argument('name', help='Feature name (e.g., task, project, note)')
    parser.add_argument('--crud', action='store_true', help='Generate CRUD operations')
    parser.add_argument('--with-api', action='store_true', help='Include API routes template')
    parser.add_argument('--with-local', action='store_true', help='Include local storage datasource')
    
    args = parser.parse_args()
    
    options = {
        'crud': args.crud,
        'with_api': args.with_api,
        'with_local': args.with_local,
    }
    
    generate_feature(args.name, options)


if __name__ == '__main__':
    main()
