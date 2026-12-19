package com.andiekobbie.forwarderops.data

import androidx.room.*

@Entity(tableName = "picking_cache")
data class PickingCacheEntity(
    @PrimaryKey val pickingId: Long,
    val reference: String,
    val state: String,
    val riskStatus: String,
    val scheduledDate: String?,
    val lastServerSync: Long,
    val companyId: Long
)

@Entity(tableName = "mutation_outbox")
data class MutationOutboxEntity(
    @PrimaryKey val idempotencyKey: String,
    val pickingId: Long,
    val command: String,
    val payloadJson: String,
    val createdAt: Long,
    val attempts: Int = 0,
    val acknowledgedAt: Long? = null
)

@Dao
interface OperationsDao {
    @Query("SELECT * FROM picking_cache WHERE companyId = :companyId ORDER BY scheduledDate")
    fun observePickings(companyId: Long): kotlinx.coroutines.flow.Flow<List<PickingCacheEntity>>
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun cachePickings(records: List<PickingCacheEntity>)
    @Insert(onConflict = OnConflictStrategy.ABORT)
    suspend fun enqueueMutation(item: MutationOutboxEntity)
    @Query("SELECT * FROM mutation_outbox WHERE acknowledgedAt IS NULL ORDER BY createdAt")
    suspend fun pendingMutations(): List<MutationOutboxEntity>
    @Query("UPDATE mutation_outbox SET acknowledgedAt = :acknowledgedAt WHERE idempotencyKey = :key")
    suspend fun acknowledge(key: String, acknowledgedAt: Long)
}

@Database(entities = [PickingCacheEntity::class, MutationOutboxEntity::class], version = 2, exportSchema = true)
abstract class OperationsDatabase : RoomDatabase() {
    abstract fun operationsDao(): OperationsDao
}
