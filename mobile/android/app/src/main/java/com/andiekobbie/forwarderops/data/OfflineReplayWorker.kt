package com.andiekobbie.forwarderops.data

import android.content.Context
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken

class OfflineReplayWorker(
    appContext: Context,
    params: WorkerParameters
) : CoroutineWorker(appContext, params) {
    override suspend fun doWork(): Result {
        val store = SecureWorkspaceStore(applicationContext)
        val baseUrl = store.baseUrl() ?: return Result.failure()
        val apiKey = store.apiKey() ?: return Result.failure()
        val dao = OperationsDatabaseProvider.get(applicationContext).operationsDao()
        val api = OdooApiFactory.create(baseUrl, apiKey)
        val gson = Gson()
        return try {
            for (mutation in dao.pendingMutations()) {
                when (mutation.command) {
                    "queue_address_assessment" -> {
                        val type = object : TypeToken<Map<String, Any>>() {}.type
                        val payload: Map<String, Any> = gson.fromJson(mutation.payloadJson, type)
                        api.queueAssessment(mapOf(
                            "picking_id" to mutation.pickingId,
                            "idempotency_key" to mutation.idempotencyKey
                        ))
                        dao.acknowledge(mutation.idempotencyKey, System.currentTimeMillis())
                    }
                    else -> return Result.failure()
                }
            }
            Result.success()
        } catch (_: Exception) {
            Result.retry()
        }
    }
}
