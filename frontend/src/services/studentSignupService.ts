import { supabase } from './supabaseClient'

export interface StudentSignupData {
  student_id: string
  email: string
  full_name: string
  dream_role?: string
  additional_info?: Record<string, any>
}

export interface StudentSignupResponse {
  success: boolean
  data?: StudentSignupData
  error?: string
}

/**
 * Create a new student signup record in Supabase
 */
export async function createStudentSignup(
  data: StudentSignupData
): Promise<StudentSignupResponse> {
  try {
    const { data: insertedData, error } = await supabase
      .from('student_signups')
      .insert({
        student_id: data.student_id,
        email: data.email,
        full_name: data.full_name,
        dream_role: data.dream_role || 'software-engineer',
        additional_info: data.additional_info || {},
        status: 'active'
      })
      .select()

    if (error) {
      return { success: false, error: error.message }
    }

    return {
      success: true,
      data: insertedData?.[0] as StudentSignupData
    }
  } catch (err) {
    const error = err as Error
    return { success: false, error: error.message }
  }
}

/**
 * Get student signup by student_id
 */
export async function getStudentSignup(
  studentId: string
): Promise<StudentSignupResponse> {
  try {
    const { data, error } = await supabase
      .from('student_signups')
      .select('*')
      .eq('student_id', studentId)
      .single()

    if (error) {
      return { success: false, error: error.message }
    }

    return {
      success: true,
      data: data as StudentSignupData
    }
  } catch (err) {
    const error = err as Error
    return { success: false, error: error.message }
  }
}

/**
 * Get student signup by email
 */
export async function getStudentByEmail(
  email: string
): Promise<StudentSignupResponse> {
  try {
    const { data, error } = await supabase
      .from('student_signups')
      .select('*')
      .eq('email', email)
      .single()

    if (error) {
      return { success: false, error: error.message }
    }

    return {
      success: true,
      data: data as StudentSignupData
    }
  } catch (err) {
    const error = err as Error
    return { success: false, error: error.message }
  }
}

/**
 * Update student signup record
 */
export async function updateStudentSignup(
  studentId: string,
  updates: Partial<StudentSignupData>
): Promise<StudentSignupResponse> {
  try {
    const { data, error } = await supabase
      .from('student_signups')
      .update(updates)
      .eq('student_id', studentId)
      .select()

    if (error) {
      return { success: false, error: error.message }
    }

    return {
      success: true,
      data: data?.[0] as StudentSignupData
    }
  } catch (err) {
    const error = err as Error
    return { success: false, error: error.message }
  }
}

/**
 * Delete student signup record
 */
export async function deleteStudentSignup(
  studentId: string
): Promise<{ success: boolean; error?: string }> {
  try {
    const { error } = await supabase
      .from('student_signups')
      .delete()
      .eq('student_id', studentId)

    if (error) {
      return { success: false, error: error.message }
    }

    return { success: true }
  } catch (err) {
    const error = err as Error
    return { success: false, error: error.message }
  }
}

/**
 * List all student signups with pagination
 */
export async function listStudentSignups(
  limit: number = 50,
  offset: number = 0
): Promise<{
  success: boolean
  data?: StudentSignupData[]
  count?: number
  error?: string
}> {
  try {
    const { data, error } = await supabase
      .from('student_signups')
      .select('*', { count: 'exact' })
      .range(offset, offset + limit - 1)

    if (error) {
      return { success: false, error: error.message }
    }

    return {
      success: true,
      data: data as StudentSignupData[],
      count: data?.length || 0
    }
  } catch (err) {
    const error = err as Error
    return { success: false, error: error.message }
  }
}

/**
 * Search student signups
 */
export async function searchStudentSignups(
  query: string,
  searchField: 'student_id' | 'email' | 'full_name' = 'full_name'
): Promise<{
  success: boolean
  data?: StudentSignupData[]
  count?: number
  error?: string
}> {
  try {
    const { data, error } = await supabase
      .from('student_signups')
      .select('*')
      .ilike(searchField, `%${query}%`)

    if (error) {
      return { success: false, error: error.message }
    }

    return {
      success: true,
      data: data as StudentSignupData[],
      count: data?.length || 0
    }
  } catch (err) {
    const error = err as Error
    return { success: false, error: error.message }
  }
}
