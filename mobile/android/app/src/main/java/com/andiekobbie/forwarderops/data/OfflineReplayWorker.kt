package com.andiekobbie.forwarderops.data

import android.content.Context
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import retrofit2.HttpException
import com.google.gson.JsonParser

class OfflineReplayWorker(appContext: Context, params: WorkerParameters) :
    CoroutineWorker(appContext, params) {
    override suspend fun doWork(): Result {
        val store = SecureWorkspaceStore(applicationContext)
        val baseUrl = store.baseUrl() ?: return Result.failure()
        val apiKey = store.apiKey() ?: return Result.failure()
        val dao = OperationsDatabaseProvider.get(applicationContext).operationsDao()
        val api = OdooApiFactory.create(baseUrl, apiKey)
        return try {
            for (mutation in dao.pendingMutations()) {
                when (mutation.command) {
                    "queue_address_assessment" -> {
                        val payload = JsonParser.parseString(mutation.payloadJson).asJsonObject
                        api.queueAssessment(mapOf(
                            "picking_id" to mutation.pickingId,
                            "company_id" to payload.get("company_id").asInt,
                            "idempotency_key" to mutation.idempotencyKey
                        ))
                        dao.acknowledge(mutation.idempotencyKey, System.currentTimeMillis())
                    }
                    else -> return Result.failure()
                }
            }
            Result.success()
        } catch (error: HttpException) {
            if (error.code() in listOf(400, 401, 403, 404, 409, 422)) Result.failure() else Result.retry()
        } catch (_: Exception) {
            Result.retry()
        }
    }
}
