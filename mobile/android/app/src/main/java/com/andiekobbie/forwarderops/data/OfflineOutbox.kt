package com.andiekobbie.forwarderops.data

import android.content.Context
import androidx.work.Constraints
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import com.google.gson.Gson
import java.util.UUID

class OfflineOutbox(private val context: Context) {
    suspend fun queueAddressAssessment(pickingId: Long, companyId: Int) {
        val key = UUID.randomUUID().toString()
        val payload = Gson().toJson(mapOf("picking_id" to pickingId, "company_id" to companyId, "idempotency_key" to key))
        OperationsDatabaseProvider.get(context).operationsDao().enqueueMutation(
            MutationOutboxEntity(key, pickingId, "queue_address_assessment", payload, System.currentTimeMillis())
        )
        val request = OneTimeWorkRequestBuilder<OfflineReplayWorker>()
            .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
            .build()
        WorkManager.getInstance(context).enqueueUniqueWork(
            "forwarder-offline-outbox", ExistingWorkPolicy.APPEND_OR_REPLACE, request
        )
    }
}
