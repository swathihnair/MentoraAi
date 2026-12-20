import { useState, useRef } from 'react'
import { Upload, AlertCircle, CheckCircle } from 'lucide-react'
import { supabase } from '../../services/supabaseClient'

interface ResumeUploadProps {
  onUpload: (data: { path: string; fileName: string }) => void
  onError: (error: string) => void
}

export default function ResumeUpload({ onUpload, onError }: ResumeUploadProps) {
  const [isDragActive, setIsDragActive] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadedFile, setUploadedFile] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const validateFile = (file: File): string | null => {
    const allowedExtensions = ['.pdf', '.docx', '.doc', '.txt']
    const fileExtension = '.' + file.name.split('.').pop()?.toLowerCase()
    const maxSizeMB = 10

    if (!allowedExtensions.includes(fileExtension)) {
      return `Invalid file type. Allowed: ${allowedExtensions.join(', ')}`
    }

    if (file.size > maxSizeMB * 1024 * 1024) {
      return `File size exceeds ${maxSizeMB}MB limit`
    }

    return null
  }

  const handleFileUpload = async (file: File) => {
    const error = validateFile(file)
    if (error) {
      onError(error)
      return
    }

    setIsUploading(true)
    try {
      // Use backend API to upload the file
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch('http://localhost:8000/api/v1/ats/upload', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token') || ''}`
        },
        body: formData
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Upload failed')
      }

      const uploadedData = await response.json()
      
      setUploadedFile(file.name)
      onUpload({
        path: uploadedData.file_path,
        fileName: uploadedData.file_name
      })
    } catch (error) {
      onError(`Upload failed: ${error instanceof Error ? error.message : 'Unknown error'}`)
    } finally {
      setIsUploading(false)
    }
  }

  const handleDrag = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setIsDragActive(true)
    } else if (e.type === 'dragleave') {
      setIsDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragActive(false)

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files[0])
    }
  }

  return (
    <div className="comic-panel p-8 space-y-6">
      <div>
        <h2 className="font-comic text-2xl mb-2">Step 1: Upload Your Resume</h2>
        <p className="text-ink-light">Upload your current resume in PDF, DOCX, DOC, or TXT format</p>
      </div>

      {/* Upload Area */}
      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        className={`border-4 border-dashed rounded-lg p-12 text-center transition-all ${
          isDragActive ? 'border-cobalt bg-blue-50' : 'border-ink hover:border-cobalt'
        } ${isUploading ? 'opacity-50' : ''}`}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,.doc,.txt"
          onChange={(e) => e.target.files && handleFileUpload(e.target.files[0])}
          className="hidden"
        />

        <Upload size={48} className="mx-auto mb-4 text-cobalt" />
        <p className="font-comic text-lg mb-2">
          {isDragActive ? 'Drop your resume here' : 'Drag & drop your resume here'}
        </p>
        <p className="text-sm text-ink-light mb-4">or click to select a file</p>

        <button
          onClick={() => fileInputRef.current?.click()}
          disabled={isUploading}
          className="comic-panel px-6 py-3 bg-cobalt text-paper font-comic hover:shadow-comic transition-all disabled:opacity-50"
        >
          {isUploading ? '📤 Uploading...' : '📁 Choose File'}
        </button>
      </div>

      {/* File Info */}
      {uploadedFile && (
        <div className="comic-panel p-4 bg-green-100 border-2 border-green-500 flex gap-3 items-start">
          <CheckCircle className="text-green-600 flex-shrink-0 mt-1" size={24} />
          <div>
            <p className="font-comic text-green-800 font-bold">Resume uploaded successfully!</p>
            <p className="text-sm text-green-700">{uploadedFile}</p>
          </div>
        </div>
      )}

      {/* Guidelines */}
      <div className="comic-panel p-4 bg-yellow-50 border-2 border-mustard space-y-2">
        <p className="font-comic font-bold text-mustard">💡 Tips for best results:</p>
        <ul className="text-sm space-y-1 text-ink-light">
          <li>✓ Use a clear, ATS-friendly format</li>
          <li>✓ Avoid images, tables, and special formatting</li>
          <li>✓ Keep file size under 10MB</li>
          <li>✓ Supported formats: PDF, DOCX, DOC, TXT</li>
        </ul>
      </div>
    </div>
  )
}
