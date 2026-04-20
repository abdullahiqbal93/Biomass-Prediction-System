export interface BiomassTarget {
    name: string;
    value: number;
    weight: number;
    description: string;
    info?: string;
}
  
export interface ImagePrediction {
    file: File;
    previewUrl: string;
    predictions: BiomassTarget[] | null;
    isLoading: boolean;
    error: string | null;
}

export interface PredictionResponse {
    predictions: {
        Dry_Green_g: number;
        Dry_Dead_g: number;
        Dry_Clover_g: number;
        GDM_g: number;
        Dry_Total_g: number;
    };
    status: string;
    filename: string;
}

export interface ApiError {
    detail: string;
}
