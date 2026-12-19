package com.andiekobbie.forwarderops.data

import retrofit2.http.Body
import retrofit2.http.POST

interface OperationsApi {
    @POST("json/2/forwarder.mobile.api/get_my_operations_context")
    suspend fun getContext(@Body args: Map<String, @JvmSuppressWildcards Any?> = emptyMap()): Map<String, Any?>
    @POST("json/2/forwarder.mobile.api/list_my_pickings")
    suspend fun listPickings(@Body args: Map<String, @JvmSuppressWildcards Any?>): List<Map<String, Any?>>
    @POST("json/2/forwarder.mobile.api/resolve_transfer_reference")
    suspend fun resolveTransferReference(@Body args: Map<String, @JvmSuppressWildcards Any?>): Map<String, Any?>
    @POST("json/2/forwarder.mobile.api/get_picking_detail")
    suspend fun getPickingDetail(@Body args: Map<String, @JvmSuppressWildcards Any?>): Map<String, Any?>
    @POST("json/2/forwarder.mobile.api/queue_address_assessment")
    suspend fun queueAssessment(@Body args: Map<String, @JvmSuppressWildcards Any?>): Map<String, Any?>
    @POST("json/2/forwarder.mobile.api/start_recipient_verification")
    suspend fun startRecipientVerification(@Body args: Map<String, @JvmSuppressWildcards Any?>): Map<String, Any?>
    @POST("json/2/forwarder.mobile.api/submit_pod_evidence")
    suspend fun submitPodEvidence(@Body args: Map<String, @JvmSuppressWildcards Any?>): Map<String, Any?>
    @POST("json/2/forwarder.mobile.api/record_delivery_outcome")
    suspend fun recordDeliveryOutcome(@Body args: Map<String, @JvmSuppressWildcards Any?>): Map<String, Any?>
}
