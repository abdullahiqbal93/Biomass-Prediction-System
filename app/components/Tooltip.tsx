import React from 'react';

interface TooltipProps {
    content: string;
    children: React.ReactNode;
}

export default function Tooltip({ content, children }: TooltipProps) {
    return (
        <div className="group relative list-none inline-block">
            {children}
            <div className="absolute bottom-full left-1/2 mb-2 w-72 -translate-x-1/2 transform rounded-lg bg-gray-900 px-4 py-3 text-center text-sm text-white opacity-0 transition-opacity duration-200 group-hover:opacity-100 pointer-events-none z-[1000] shadow-xl">
                {content}
                <div className="absolute top-full left-1/2 -mt-px -ml-1 border-4 border-transparent border-t-gray-900" />
            </div>
        </div>
    );
}

export function InfoIcon({ className = "w-4 h-4" }: { className?: string }) {
    return (
        <svg
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
            strokeWidth={2}
            stroke="currentColor"
            className={className}
        >
            <path strokeLinecap="round" strokeLinejoin="round" d="M11.25 11.25l.041-.02a.75.75 0 011.063.852l-.708 2.836a.75.75 0 001.063.853l.041-.021M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-9-3.75h.008v.008H12V8.25z" />
        </svg>
    );
}
