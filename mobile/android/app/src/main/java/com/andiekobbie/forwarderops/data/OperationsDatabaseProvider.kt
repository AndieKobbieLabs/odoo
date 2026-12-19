package com.andiekobbie.forwarderops.data

import android.content.Context
import androidx.room.Room

object OperationsDatabaseProvider {
    @Volatile private var instance: OperationsDatabase? = null

    fun get(context: Context): OperationsDatabase =
        instance ?: synchronized(this) {
            instance ?: Room.databaseBuilder(
                context.applicationContext,
                OperationsDatabase::class.java,
                "forwarder-operations.db"
            ).build().also { instance = it }
        }
}
