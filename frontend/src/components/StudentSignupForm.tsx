import React, { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { AlertCircle, Loader } from 'lucide-react'
import { createStudentSignup } from '@/services/studentSignupService'

const signupSchema = z.object({
  student_id: z.string().min(3, 'Student ID is required').max(50),
  email: z.string().email('Invalid email address'),
  full_name: z.string().min(2, 'Full name is required'),
  password: z.string().min(6, 'Password must be at least 6 characters'),
  confirmPassword: z.string(),
  dream_role: z.string().default('software-engineer'),
  phone: z.string().optional(),
  university: z.string().optional(),
}).refine((data) => data.password === data.confirmPassword, {
  message: "Passwords don't match",
  path: ["confirmPassword"],
})

type SignupFormData = z.infer<typeof signupSchema>

interface StudentSignupFormProps {
  onSuccess?: (data: SignupFormData) => void
  onError?: (error: string) => void
}

export default function StudentSignupForm({
  onSuccess,
  onError
}: StudentSignupFormProps) {
  const [isLoading, setIsLoading] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string>('')
  const [successMessage, setSuccessMessage] = useState<string>('')

  const {
    register,
    handleSubmit,
    formState: { errors },
    watch,
    reset
  } = useForm<SignupFormData>({
    resolver: zodResolver(signupSchema)
  })

  const password = watch('password')

  const onSubmit = async (data: SignupFormData) => {
    setIsLoading(true)
    setErrorMessage('')
    setSuccessMessage('')

    try {
      // Store student signup in Supabase
      const result = await createStudentSignup({
        student_id: data.student_id,
        email: data.email,
        full_name: data.full_name,
        dream_role: data.dream_role,
        additional_info: {
          phone: data.phone,
          university: data.university,
          signup_date: new Date().toISOString()
        }
      })

      if (!result.success) {
        const errorMsg = result.error || 'Failed to create signup'
        setErrorMessage(errorMsg)
        onError?.(errorMsg)
        return
      }

      setSuccessMessage('Signup record created in Supabase!')
      
      // Here you would typically also call your backend signup API
      // to create the user in SQLite and get the JWT token
      
      onSuccess?.(data)
      reset()
    } catch (error) {
      const errorMsg = error instanceof Error ? error.message : 'An error occurred'
      setErrorMessage(errorMsg)
      onError?.(errorMsg)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="w-full max-w-md mx-auto p-6 bg-paper border-2 border-ink rounded-lg">
      <h2 className="text-2xl font-bold mb-6 font-comic">Student Signup</h2>

      {errorMessage && (
        <div className="mb-4 p-4 bg-tomato-light border-2 border-tomato rounded-lg flex items-start gap-3">
          <AlertCircle className="text-tomato flex-shrink-0 mt-1" size={20} />
          <p className="text-sm text-ink">{errorMessage}</p>
        </div>
      )}

      {successMessage && (
        <div className="mb-4 p-4 bg-green-100 border-2 border-green-600 rounded-lg">
          <p className="text-sm text-green-800">{successMessage}</p>
        </div>
      )}

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        {/* Student ID */}
        <div>
          <label className="block text-sm font-bold mb-2 text-ink">
            Student ID *
          </label>
          <input
            {...register('student_id')}
            type="text"
            placeholder="e.g., 2024001 or CSE-001"
            className="w-full px-3 py-2 border-2 border-ink rounded-lg font-mono focus:outline-none focus:border-cobalt"
          />
          {errors.student_id && (
            <p className="text-xs text-tomato mt-1">{errors.student_id.message}</p>
          )}
        </div>

        {/* Email */}
        <div>
          <label className="block text-sm font-bold mb-2 text-ink">
            Email *
          </label>
          <input
            {...register('email')}
            type="email"
            placeholder="your@email.com"
            className="w-full px-3 py-2 border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt"
          />
          {errors.email && (
            <p className="text-xs text-tomato mt-1">{errors.email.message}</p>
          )}
        </div>

        {/* Full Name */}
        <div>
          <label className="block text-sm font-bold mb-2 text-ink">
            Full Name *
          </label>
          <input
            {...register('full_name')}
            type="text"
            placeholder="John Doe"
            className="w-full px-3 py-2 border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt"
          />
          {errors.full_name && (
            <p className="text-xs text-tomato mt-1">{errors.full_name.message}</p>
          )}
        </div>

        {/* Dream Role */}
        <div>
          <label className="block text-sm font-bold mb-2 text-ink">
            Dream Role
          </label>
          <select
            {...register('dream_role')}
            className="w-full px-3 py-2 border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt"
          >
            <option value="software-engineer">Software Engineer</option>
            <option value="faang-engineer">FAANG Engineer</option>
            <option value="backend-developer">Backend Developer</option>
            <option value="full-stack">Full Stack Developer</option>
            <option value="data-scientist">Data Scientist</option>
            <option value="product-manager">Product Manager</option>
          </select>
        </div>

        {/* University */}
        <div>
          <label className="block text-sm font-bold mb-2 text-ink">
            University (Optional)
          </label>
          <input
            {...register('university')}
            type="text"
            placeholder="Your University"
            className="w-full px-3 py-2 border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt"
          />
        </div>

        {/* Phone */}
        <div>
          <label className="block text-sm font-bold mb-2 text-ink">
            Phone (Optional)
          </label>
          <input
            {...register('phone')}
            type="tel"
            placeholder="+91-9876543210"
            className="w-full px-3 py-2 border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt"
          />
        </div>

        {/* Password */}
        <div>
          <label className="block text-sm font-bold mb-2 text-ink">
            Password *
          </label>
          <input
            {...register('password')}
            type="password"
            placeholder="••••••"
            className="w-full px-3 py-2 border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt"
          />
          {errors.password && (
            <p className="text-xs text-tomato mt-1">{errors.password.message}</p>
          )}
        </div>

        {/* Confirm Password */}
        <div>
          <label className="block text-sm font-bold mb-2 text-ink">
            Confirm Password *
          </label>
          <input
            {...register('confirmPassword')}
            type="password"
            placeholder="••••••"
            className="w-full px-3 py-2 border-2 border-ink rounded-lg focus:outline-none focus:border-cobalt"
          />
          {errors.confirmPassword && (
            <p className="text-xs text-tomato mt-1">{errors.confirmPassword.message}</p>
          )}
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={isLoading}
          className="w-full px-4 py-3 bg-cobalt text-white border-2 border-ink rounded-lg font-bold transition-all hover:shadow-comic-sm disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
        >
          {isLoading ? (
            <>
              <Loader size={18} className="animate-spin" />
              Creating Account...
            </>
          ) : (
            'Create Account'
          )}
        </button>
      </form>

      <p className="text-xs text-ink mt-4 text-center">
        * Required fields
      </p>
    </div>
  )
}
