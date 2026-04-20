'use client';

import { TransformWrapper, TransformComponent, useControls } from 'react-zoom-pan-pinch';
import { useState } from 'react';

interface ZoomableImageProps {
    src: string;
    alt: string;
}

export default function ZoomableImage({ src, alt }: ZoomableImageProps) {
    const [isHovered, setIsHovered] = useState(false);

    return (
        <div
            className="relative w-full h-full bg-gray-50 rounded-2xl overflow-hidden group"
            onMouseEnter={() => setIsHovered(true)}
            onMouseLeave={() => setIsHovered(false)}
        >
            {isHovered && (
                <div className="absolute top-4 right-4 z-50 bg-black/60 backdrop-blur text-white px-3 py-1 rounded-full text-xs font-bold pointer-events-none transition-opacity animate-fade-in">
                    Scroll/Pinch to Zoom
                </div>
            )}

            <TransformWrapper
                initialScale={1}
                minScale={0.1}
                maxScale={8}
                centerOnInit={true}
            >
                {({ zoomIn, zoomOut, resetTransform }) => (
                    <>
                        <div className="absolute bottom-4 right-4 flex gap-2 z-50">
                            <button
                                onClick={(e) => {
                                    e.stopPropagation();
                                    zoomIn();
                                }}
                                className="p-2.5 bg-white/95 backdrop-blur text-gray-700 rounded-xl shadow-xl hover:bg-white hover:text-emerald-600 transition-all active:scale-95 flex items-center justify-center border border-gray-100"
                                title="Zoom In"
                            >
                                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2.5} stroke="currentColor" className="w-5 h-5">
                                    <path strokeLinecap="round" strokeLinejoin="round" d="M12 4.5v15m7.5-7.5h-15" />
                                </svg>
                            </button>
                            <button
                                onClick={(e) => {
                                    e.stopPropagation();
                                    zoomOut();
                                }}
                                className="p-2.5 bg-white/95 backdrop-blur text-gray-700 rounded-xl shadow-xl hover:bg-white hover:text-emerald-600 transition-all active:scale-95 flex items-center justify-center border border-gray-100"
                                title="Zoom Out"
                            >
                                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2.5} stroke="currentColor" className="w-5 h-5">
                                    <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 12h-15" />
                                </svg>
                            </button>
                            <button
                                onClick={(e) => {
                                    e.stopPropagation();
                                    resetTransform();
                                }}
                                className="p-2.5 bg-white/95 backdrop-blur text-gray-700 rounded-xl shadow-xl hover:bg-white hover:text-emerald-600 transition-all active:scale-95 flex items-center justify-center border border-gray-100"
                                title="Reset View"
                            >
                                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2.5} stroke="currentColor" className="w-5 h-5">
                                    <path strokeLinecap="round" strokeLinejoin="round" d="M16.023 9.348h4.992v-.001M2.985 19.644v-4.992m0 0h4.992m-4.993 0l3.181 3.183a8.25 8.25 0 0013.803-3.7M4.031 9.865a8.25 8.25 0 0113.803-3.7l3.181 3.182m0-4.991v4.99" />
                                </svg>
                            </button>
                        </div>

                        <TransformComponent
                            wrapperClass="!w-full !h-full"
                            contentClass="!w-full !h-full"
                            wrapperStyle={{ width: "100%", height: "100%" }}
                        >
                            <img
                                src={src}
                                alt={alt}
                                className="w-full h-full object-contain cursor-move"
                                draggable={false}
                            />
                        </TransformComponent>
                    </>
                )}
            </TransformWrapper>
        </div>
    );
}
