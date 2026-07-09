import { useCallback } from "react"
import { useDropzone } from "react-dropzone"
import { Upload, X } from "lucide-react"

interface ImageUploadProps {
  files: File[]
  onChange: (files: File[]) => void
}

export default function ImageUpload({ files, onChange }: ImageUploadProps) {
  const onDrop = useCallback(
    (accepted: File[]) => {
      onChange([...files, ...accepted])
    },
    [files, onChange],
  )

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "image/*": [".jpg", ".jpeg", ".png", ".gif"], "application/pdf": [".pdf"] },
    maxSize: 10 * 1024 * 1024,
  })

  function remove(i: number) {
    onChange(files.filter((_, idx) => idx !== i))
  }

  return (
    <div>
      <div
        {...getRootProps()}
        className={`flex cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed p-6 text-center transition-colors ${
          isDragActive
            ? "border-accent bg-amber-50/30"
            : "border-border bg-[#F8F7F4] hover:border-accent/50"
        }`}
      >
        <input {...getInputProps()} />
        <Upload size={24} className="mb-2 text-muted" />
        <p className="text-sm font-medium text-text-secondary">
          {isDragActive ? "Drop files here" : "Drag & drop files, or click to browse"}
        </p>
        <p className="mt-1 text-[11px] text-muted">
          Police abstract, P50 form, ID card, damage photos (max 10 MB each)
        </p>
      </div>

      {files.length > 0 && (
        <div className="mt-3 grid grid-cols-4 gap-2">
          {files.map((f, i) => (
            <div key={i} className="group relative rounded-md border border-border bg-surface p-2">
              <button
                type="button"
                onClick={() => remove(i)}
                className="absolute -right-1.5 -top-1.5 flex h-5 w-5 items-center justify-center rounded-full bg-negative text-white opacity-0 transition-opacity group-hover:opacity-100"
              >
                <X size={10} />
              </button>
              <p className="truncate text-xs font-medium">{f.name}</p>
              <p className="text-[10px] text-muted">{(f.size / 1024).toFixed(0)} KB</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
