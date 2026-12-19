package com.andiekobbie.forwarderops.data

import android.content.Context
import androidx.work.Constraints
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.NetworkType
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import java.util.concurrent.TimeUnit

object OfflineSyncScheduler {
    fun schedule(context: Context) {
        val request = PeriodicWorkRequestBuilder<OfflineReplayWorker>(15, TimeUnit.MINUTES)
            .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
            .build()
        WorkManager.getInstance(context).enqueueUniquePeriodicWork(
            "forwarder-offline-outbox-periodic",
            ExistingPeriodicWorkPolicy.KEEP,
            request
        )
    }
}
