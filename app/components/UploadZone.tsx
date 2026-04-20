'use client';

import { useRef, useState } from 'react';

interface UploadZoneProps {
    onFilesSelected: (files: File[]) => void;
    isCompact?: boolean;
}

export default function UploadZone({ onFilesSelected, isCompact = false }: UploadZoneProps) {
    const [isDragging, setIsDragging] = useState(false);
    const fileInputRef = useRef<HTMLInputElement>(null);

    const handleDragEnter = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(true);
    };

    const handleDragLeave = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);
    };

    const handleDragOver = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);

        const files = Array.from(e.dataTransfer.files || []);
        if (files.length > 0) {
            onFilesSelected(files);
        }
    };

    const handleBrowseClick = () => {
        fileInputRef.current?.click();
    };

    const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const files = Array.from(e.target.files || []);
        if (files.length > 0) {
            onFilesSelected(files);
        }
    };

    if (isCompact) {
        return (
            <div
                onClick={handleBrowseClick}
                onDragEnter={handleDragEnter}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                className={`
          relative overflow-hidden rounded-xl border-2 border-dashed transition-all duration-300 cursor-pointer group
          flex items-center justify-center p-4 h-full min-h-[70px]
          ${isDragging
                        ? 'border-emerald-500 bg-emerald-50'
                        : 'border-gray-200 hover:border-emerald-300 hover:bg-gray-50'
                    }
        `}
            >
                <input
                    ref={fileInputRef}
                    type="file"
                    accept="image/jpeg,image/jpg,image/png"
                    onChange={handleFileInputChange}
                    className="hidden"
                    multiple
                />
                <div className="text-center">
                    <span className="text-2xl block mb-1 group-hover:scale-110 transition-transform">➕</span>
                    <span className="text-xs font-medium text-gray-500">Add Images</span>
                </div>
            </div>
        );
    }

    return (
        <div
            onClick={handleBrowseClick}
            onDragEnter={handleDragEnter}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            className={`
        relative overflow-hidden rounded-3xl border-2 border-dashed transition-all duration-300 cursor-pointer group
        ${isDragging
                    ? 'border-emerald-500 bg-emerald-50 scale-[1.02] shadow-xl shadow-emerald-100'
                    : 'border-gray-200 hover:border-emerald-300 bg-white/50 hover:bg-white/80'
                }
      `}
        >
            <input
                ref={fileInputRef}
                type="file"
                accept="image/jpeg,image/jpg,image/png"
                onChange={handleFileInputChange}
                className="hidden"
                multiple
            />

            <div className="py-20 px-6 text-center relative z-10">
                <div className={`
          w-20 h-20 mx-auto bg-gradient-to-br from-emerald-100 to-sky-100 rounded-full 
          flex items-center justify-center mb-6 transition-transform duration-500
          ${isDragging ? 'scale-110 rotate-12' : 'group-hover:scale-105 group-hover:-rotate-3'}
        `}>
                    <svg xmlns="http://www.w3.org/2000/svg" className="h-10 w-10 text-emerald-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                </div>

                <h3 className="text-2xl font-bold text-gray-800 mb-2">
                    Drop pasture images here
                </h3>
                <p className="text-gray-500 max-w-sm mx-auto mb-8">
                    Support for JPG, PNG. Our AI will analyze biomass components instantly.
                </p>

                <button className="mx-auto px-6 py-3 bg-emerald-600 text-white rounded-xl font-bold shadow-lg shadow-emerald-200 group-hover:bg-emerald-700 transition-all flex items-center gap-2">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor" className="w-5 h-5">
                        <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
                    </svg>
                    Browse Files
                </button>
            </div>

            <div className="absolute inset-0 z-0 opacity-[0.03]"
                style={{
                    backgroundImage: 'radial-gradient(#000 1px, transparent 1px)',
                    backgroundSize: '20px 20px'
                }}
            ></div>
        </div>
    );
}
