package com.andiekobbie.forwarderops.data

import android.content.Context
import androidx.room.Room
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase

object OperationsDatabaseProvider {
    private val MIGRATION_1_2 = object : Migration(1, 2) {
        override fun migrate(db: SupportSQLiteDatabase) {
            db.execSQL("ALTER TABLE picking_cache ADD COLUMN companyId INTEGER NOT NULL DEFAULT 0")
        }
    }

    @Volatile private var instance: OperationsDatabase? = null

    fun get(context: Context): OperationsDatabase =
        instance ?: synchronized(this) {
            instance ?: Room.databaseBuilder(
                context.applicationContext,
                OperationsDatabase::class.java,
                "forwarder-operations.db"
            ).addMigrations(MIGRATION_1_2).build().also { instance = it }
        }
}
