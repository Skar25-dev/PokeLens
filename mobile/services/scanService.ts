import { File } from "expo-file-system";
import { apiFetch } from "./api";
import { ScanResult } from "@/types/card";

/**
 * Envía una foto (uri local del dispositivo) al backend para identificarla.
 */
export async function scanCard(photoUri: string): Promise<ScanResult> {
    const formData = new FormData();

    // Con el fetch de Expo (SDK 54 o superior) los ficheros se adjuntan con File,
    // no con el objeto { uri, name, type } de React Native.
    formData.append("file", new File(photoUri) as any);

    return apiFetch<ScanResult>("/scan", {
        method: "POST",
        body: formData,
    });
}