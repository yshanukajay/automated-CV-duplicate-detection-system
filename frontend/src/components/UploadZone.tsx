import React, { useRef, useState } from "react";
import { UploadCloud } from "lucide-react";

interface UploadZoneProps {
  onUpload: (files: File[]) => Promise<void>;
  isUploading: boolean;
}

export const UploadZone: React.FC<UploadZoneProps> = ({ onUpload, isUploading }) => {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleFiles = async (fileList: FileList | null) => {
    if (!fileList || fileList.length === 0) return;
    await onUpload(Array.from(fileList));
    if (inputRef.current) {
      inputRef.current.value = "";
    }
  };

  return (
    <div className="card">
      <div
        className={`upload-zone ${isDragging ? "dragging" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setIsDragging(false);
          void handleFiles(e.dataTransfer.files);
        }}
        onClick={() => inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          multiple
          accept=".pdf,.docx"
          style={{ display: "none" }}
          onChange={(e) => void handleFiles(e.target.files)}
        />
        <UploadCloud size={32} color="#4f46e5" />
        <h3 style={{ margin: "10px 0 4px" }}>
          {isUploading ? "Processing & Analyzing CVs..." : "Upload Candidate CVs (PDF, DOCX)"}
        </h3>
        <p style={{ margin: 0, color: "#64748b", fontSize: "13.5px" }}>
          Drag and drop multiple CV files here, or click to browse. TF-IDF similarity runs automatically.
        </p>
      </div>
    </div>
  );
};
