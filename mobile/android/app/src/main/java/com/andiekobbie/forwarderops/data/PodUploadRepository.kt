package com.andiekobbie.forwarderops.data

import android.util.Base64
import java.io.File

class PodUploadRepository(
    private val api: OperationsApi
) {
    suspend fun uploadPhoto(pickingId: Long, companyId: Int, file: File, latitude: Double? = null, longitude: Double? = null): Map<String, Any?> {
        require(file.exists() && file.length() <= 2L * 1024L * 1024L) { "POD image must be no larger than 2 MB." }
        val encoded = Base64.encodeToString(file.readBytes(), Base64.NO_WRAP)
        return api.submitPodEvidence(mapOf(
            "picking_id" to pickingId.toInt(),
            "company_id" to companyId,
            "evidence_type" to "photo",
            "file_name" to file.name,
            "mime_type" to "image/jpeg",
            "content_base64" to encoded,
            "latitude" to latitude,
            "longitude" to longitude
        ))
    }
}
