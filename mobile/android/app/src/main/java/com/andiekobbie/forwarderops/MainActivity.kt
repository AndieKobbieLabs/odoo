package com.andiekobbie.forwarderops

import android.os.Bundle
import android.content.Intent
import android.net.Uri
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.ui.window.Dialog
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import com.andiekobbie.forwarderops.data.OdooApiFactory
import com.andiekobbie.forwarderops.data.OfflineOutbox
import com.andiekobbie.forwarderops.data.OfflineSyncScheduler
import com.andiekobbie.forwarderops.data.OperationsDatabaseProvider
import com.andiekobbie.forwarderops.data.PickingCacheEntity
import kotlinx.coroutines.flow.first
import com.andiekobbie.forwarderops.data.PodUploadRepository
import com.andiekobbie.forwarderops.ui.PodCameraScreen
import com.andiekobbie.forwarderops.ui.BarcodeScannerScreen
import com.andiekobbie.forwarderops.data.SecureWorkspaceStore
import com.andiekobbie.forwarderops.ui.theme.ForwarderTheme
import com.andiekobbie.forwarderops.ui.theme.OdooCard
import com.andiekobbie.forwarderops.ui.theme.RiskPill
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    @OptIn(ExperimentalMaterial3Api::class)
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val store = SecureWorkspaceStore(this)
        setContent {
            var brandPrimary by remember { mutableStateOf<String?>(null) }
            var brandSecondary by remember { mutableStateOf<String?>(null) }
            var activeCompanyId by remember { mutableStateOf<Int?>(null) }
            var canWarehouse by remember { mutableStateOf(false) }
            var canRider by remember { mutableStateOf(false) }
            ForwarderTheme(brandPrimaryHex = brandPrimary, brandSecondaryHex = brandSecondary) {
                var baseUrl by remember { mutableStateOf(store.baseUrl() ?: BuildConfig.ODOO_BASE_URL) }
                var apiKey by remember { mutableStateOf("") }
                var connected by remember { mutableStateOf(false) }
                var mode by remember { mutableStateOf("warehouse") }
                var status by remember { mutableStateOf("Connect to your Odoo workspace.") }
                var appName by remember { mutableStateOf("Forwarder Operations") }
                var companies by remember { mutableStateOf<List<Pair<Int, String>>>(emptyList()) }
                var companyMenuExpanded by remember { mutableStateOf(false) }
                var detail by remember { mutableStateOf<Map<String, Any?>?>(null) }
                var cameraPickingId by remember { mutableStateOf<Long?>(null) }
                var scanning by remember { mutableStateOf(false) }
                val pickings = remember { mutableStateListOf<Map<String, Any?>>() }
                val scope = rememberCoroutineScope()

                fun loadPickings() {
                    scope.launch {
                        try {
                            val key = apiKey.ifBlank { store.apiKey().orEmpty() }
                            val rows = OdooApiFactory.create(baseUrl, key).listPickings(
                                mapOf("mode" to mode, "limit" to 100, "offset" to 0, "company_id" to activeCompanyId)
                            )
                            pickings.clear()
                            pickings.addAll(rows)
                            val company = activeCompanyId ?: 0
                            val now = System.currentTimeMillis()
                            val cached = rows.mapNotNull { row ->
                                val id = (row["id"] as? Number)?.toLong() ?: return@mapNotNull null
                                PickingCacheEntity(
                                    pickingId = id,
                                    reference = row["name"]?.toString() ?: id.toString(),
                                    state = row["state"]?.toString() ?: "unknown",
                                    riskStatus = row["risk_status"]?.toString() ?: "unscored",
                                    scheduledDate = row["scheduled_date"]?.toString(),
                                    lastServerSync = now,
                                    companyId = company.toLong()
                                )
                            }
                            OperationsDatabaseProvider.get(this@MainActivity).operationsDao().cachePickings(cached)
                            status = "${rows.size} active transfers loaded."
                        } catch (error: Exception) {
                            try {
                                val company = activeCompanyId ?: 0
                                val cached = OperationsDatabaseProvider.get(this@MainActivity)
                                    .operationsDao().observePickings(company.toLong()).first()
                                pickings.clear()
                                pickings.addAll(cached.map { row ->
                                    mapOf(
                                        "id" to row.pickingId,
                                        "name" to row.reference,
                                        "state" to row.state,
                                        "risk_status" to row.riskStatus,
                                        "scheduled_date" to row.scheduledDate,
                                        "company_id" to row.companyId
                                    )
                                })
                                status = "Offline: showing ${cached.size} cached transfers. Open details and mutations require connectivity."
                            } catch (_: Exception) {
                                status = error.message ?: "Could not load transfers."
                            }
                        }
                    }
                }

                Scaffold(topBar = { TopAppBar(title = { Text(appName) }) }) { padding ->
                    Column(Modifier.fillMaxSize().padding(padding).padding(16.dp)) {
                        if (!connected) {
                            OutlinedTextField(
                                value = baseUrl, onValueChange = { baseUrl = it },
                                label = { Text("Odoo workspace URL") }, singleLine = true,
                                modifier = Modifier.fillMaxWidth()
                            )
                            Spacer(Modifier.height(8.dp))
                            OutlinedTextField(
                                value = apiKey, onValueChange = { apiKey = it },
                                label = { Text("Odoo API key") }, singleLine = true,
                                visualTransformation = PasswordVisualTransformation(),
                                modifier = Modifier.fillMaxWidth()
                            )
                            Spacer(Modifier.height(8.dp))
                            Button(
                                onClick = {
                                    scope.launch {
                                        status = "Connecting…"
                                        try {
                                            val key = apiKey.ifBlank { store.apiKey().orEmpty() }
                                            store.save(baseUrl, key)
                                            val context = OdooApiFactory.create(baseUrl, key).getContext(emptyMap())
                                            activeCompanyId = (context["active_company_id"] as? Number)?.toInt()
                                            companies = (context["companies"] as? List<*>)?.mapNotNull { row ->
                                                val company = row as? Map<*, *> ?: return@mapNotNull null
                                                val id = (company["id"] as? Number)?.toInt() ?: return@mapNotNull null
                                                id to (company["name"]?.toString() ?: "Workspace")
                                            } ?: emptyList()
                                            val capabilities = context["capabilities"] as? Map<*, *>
                                            canWarehouse = capabilities?.get("warehouse") == true
                                            canRider = capabilities?.get("rider") == true
                                            mode = if (canWarehouse) "warehouse" else "rider"
                                            if (!canWarehouse && !canRider) error("This account has no Forwarder Operations role.")
                                            val branding = context["branding"] as? Map<*, *>
                                            brandPrimary = branding?.get("primary")?.toString()
                                            brandSecondary = branding?.get("secondary")?.toString()
                                            appName = branding?.get("app_name")?.toString() ?: "Forwarder Operations"
                                            connected = true
                                            OfflineSyncScheduler.schedule(this@MainActivity)
                                            apiKey = ""
                                            loadPickings()
                                        } catch (error: Exception) {
                                            status = error.message ?: "Connection failed."
                                        }
                                    }
                                },
                                enabled = baseUrl.startsWith("https://") &&
                                    (apiKey.isNotBlank() || store.apiKey() != null),
                                modifier = Modifier.fillMaxWidth()
                            ) { Text("Connect workspace") }
                        } else {
                            if (companies.size > 1) {
                                Box {
                                    TextButton(onClick = { companyMenuExpanded = true }) {
                                        Text(companies.firstOrNull { it.first == activeCompanyId }?.second ?: "Select workspace")
                                    }
                                    DropdownMenu(expanded = companyMenuExpanded,
                                        onDismissRequest = { companyMenuExpanded = false }) {
                                        companies.forEach { company ->
                                            DropdownMenuItem(
                                                text = { Text(company.second) },
                                                onClick = {
                                                    companyMenuExpanded = false
                                                    scope.launch {
                                                        try {
                                                            val key = store.apiKey().orEmpty()
                                                            val context = OdooApiFactory.create(baseUrl, key)
                                                                .getContext(mapOf("company_id" to company.first))
                                                            activeCompanyId = company.first
                                                            val branding = context["branding"] as? Map<*, *>
                                                            brandPrimary = branding?.get("primary")?.toString()
                                                            brandSecondary = branding?.get("secondary")?.toString()
                                                            appName = branding?.get("app_name")?.toString() ?: company.second
                                                            loadPickings()
                                                        } catch (error: Exception) {
                                                            status = error.message ?: "Could not switch workspace."
                                                        }
                                                    }
                                                }
                                            )
                                        }
                                    }
                                }
                            }
                            if (canWarehouse && canRider) {
                                SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
                                    SegmentedButton(mode == "warehouse", { mode = "warehouse"; loadPickings() },
                                        SegmentedButtonDefaults.itemShape(0, 2)) { Text("Warehouse") }
                                    SegmentedButton(mode == "rider", { mode = "rider"; loadPickings() },
                                        SegmentedButtonDefaults.itemShape(1, 2)) { Text("Rider") }
                                }
                            } else {
                                Text(if (canWarehouse) "Warehouse mode" else "Rider mode",
                                    style = MaterialTheme.typography.titleMedium)
                            }
                            Spacer(Modifier.height(12.dp))
                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                Text(if (mode == "warehouse") "Warehouse queue" else "My delivery route",
                                    style = MaterialTheme.typography.titleLarge)
                                Row {
                                    TextButton(onClick = { scanning = true }) { Text("Scan") }
                                    TextButton(onClick = { loadPickings() }) { Text("Refresh") }
                                }
                            }
                            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                items(pickings, key = { it["id"].toString() }) { item ->
                                    OdooCard {
                                        Column(Modifier.fillMaxWidth().clickable {
                                            scope.launch {
                                                try {
                                                    val key = store.apiKey().orEmpty()
                                                    detail = OdooApiFactory.create(baseUrl, key)
                                                        .getPickingDetail(mapOf("picking_id" to (item["id"] as Number).toLong().toInt(), "company_id" to activeCompanyId, "mode" to mode))
                                                } catch (error: Exception) {
                                                    status = error.message ?: "Could not load transfer."
                                                }
                                            }
                                        }.padding(12.dp)) {
                                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                                Text(item["name"]?.toString() ?: "Transfer",
                                                    style = MaterialTheme.typography.titleMedium)
                                                RiskPill(item["risk_status"]?.toString() ?: "unscored")
                                            }
                                            Text("State: ${item["state"] ?: "unknown"}")
                                            Text("Recipient: ${item["partner_name"] ?: "Not assigned"}")
                                        }
                                    }
                                }
                            }
                        }
                        Spacer(Modifier.height(8.dp))
                        Text(status, style = MaterialTheme.typography.bodySmall)
                    }
                }
                if (scanning) {
                    Dialog(onDismissRequest = { scanning = false }) {
                        Surface(shape = MaterialTheme.shapes.large, color = MaterialTheme.colorScheme.surface) {
                            BarcodeScannerScreen(
                                onScanned = { code ->
                                    scanning = false
                                    scope.launch {
                                        try {
                                            val key = store.apiKey().orEmpty()
                                            val api = OdooApiFactory.create(baseUrl, key)
                                            val resolved = api.resolveTransferReference(mapOf(
                                                "barcode" to code, "company_id" to activeCompanyId, "mode" to mode
                                            ))
                                            if (resolved["matched"] == true) {
                                                detail = api.getPickingDetail(mapOf(
                                                    "picking_id" to (resolved["picking_id"] as Number).toInt(),
                                                    "company_id" to activeCompanyId,
                                                    "mode" to mode
                                                ))
                                            } else {
                                                status = "No active outgoing transfer matches this code. Current scanner resolves transfer references only."
                                            }
                                        } catch (error: Exception) {
                                            status = error.message ?: "Barcode lookup failed."
                                        }
                                    }
                                },
                                onCancel = { scanning = false }
                            )
                        }
                    }
                }
                cameraPickingId?.let { pickingId ->
                    Dialog(onDismissRequest = { cameraPickingId = null }) {
                        Surface(shape = MaterialTheme.shapes.large, color = MaterialTheme.colorScheme.surface) {
                            PodCameraScreen(
                                onCaptured = { file, latitude, longitude ->
                                    scope.launch {
                                        try {
                                            val key = store.apiKey().orEmpty()
                                            PodUploadRepository(OdooApiFactory.create(baseUrl, key))
                                                .uploadPhoto(pickingId, activeCompanyId ?: error("No active company."), file, latitude, longitude)
                                            status = "POD photo uploaded and attached to the transfer."
                                        } catch (error: Exception) {
                                            status = error.message ?: "POD upload failed."
                                        } finally {
                                            file.delete()
                                            cameraPickingId = null
                                        }
                                    }
                                },
                                onCancel = { cameraPickingId = null }
                            )
                        }
                    }
                }
                detail?.let { record ->
                    AlertDialog(
                        onDismissRequest = { detail = null },
                        title = { Text(record["name"]?.toString() ?: "Transfer detail") },
                        text = {
                            val address = record["address"] as? Map<*, *>
                            val door = address?.get("door") as? Map<*, *>
                            Text(
                                "Risk: ${record["risk_status"]}\nRecipient: ${record["recipient"]}" +
                                    "\nPhone: ${record["recipient_phone"] ?: "Not available"}" +
                                    "\nAddress: ${address?.get("street")} ${address?.get("street2")} ${address?.get("city")} ${address?.get("postcode")}" +
                                    "\nDoor: ${door?.get("gate") ?: ""} ${door?.get("floor") ?: ""} ${door?.get("unit") ?: ""}" +
                                    "\nAccess notes: ${door?.get("access_notes") ?: "None recorded"}"
                            )
                        },
                        confirmButton = {
                            Row {
                                val phone = record["recipient_phone"]?.toString().orEmpty()
                                if (phone.isNotBlank()) {
                                    TextButton(onClick = {
                                        startActivity(Intent(Intent.ACTION_DIAL, Uri.parse("tel:$phone")))
                                    }) { Text("Call recipient") }
                                }
                                if (mode == "rider") {
                                    TextButton(onClick = {
                                        cameraPickingId = (record["id"] as Number).toLong()
                                        detail = null
                                    }) { Text("Capture POD") }
                                    TextButton(onClick = {
                                        scope.launch {
                                            try {
                                                val key = store.apiKey().orEmpty()
                                                OdooApiFactory.create(baseUrl, key).recordDeliveryOutcome(mapOf(
                                                    "picking_id" to (record["id"] as Number).toLong().toInt(),
                                                    "company_id" to activeCompanyId,
                                                    "outcome" to "delivered"
                                                ))
                                                status = "Delivered outcome recorded. Stock validation remains a separate Odoo operation."
                                                detail = null
                                            } catch (error: Exception) {
                                                status = error.message ?: "Could not record delivered outcome. Check POD requirement."
                                            }
                                        }
                                    }) { Text("Record delivered") }
                                    TextButton(onClick = {
                                        scope.launch {
                                            try {
                                                val key = store.apiKey().orEmpty()
                                                OdooApiFactory.create(baseUrl, key).recordDeliveryOutcome(mapOf(
                                                    "picking_id" to (record["id"] as Number).toLong().toInt(),
                                                    "company_id" to activeCompanyId,
                                                    "outcome" to "failed_no_answer",
                                                    "reason" to "Recipient did not answer."
                                                ))
                                                status = "Unsuccessful attempt recorded."
                                                detail = null
                                            } catch (error: Exception) {
                                                status = error.message ?: "Could not record delivery attempt."
                                            }
                                        }
                                    }) { Text("No answer") }
                                }
                                if (record["risk_status"]?.toString() == "amber") {
                                    TextButton(onClick = {
                                        scope.launch {
                                            try {
                                                val key = store.apiKey().orEmpty()
                                                OdooApiFactory.create(baseUrl, key).startRecipientVerification(
                                                    mapOf("picking_id" to (record["id"] as Number).toLong().toInt(),
                                                        "company_id" to activeCompanyId)
                                                )
                                                status = "WhatsApp verification queued. Provider delivery is not yet connected."
                                                detail = null
                                            } catch (error: Exception) {
                                                status = error.message ?: "Could not queue WhatsApp verification."
                                            }
                                        }
                                    }) { Text("Request WhatsApp pin") }
                                }
                                if (record["risk_status"]?.toString() != "green") {
                                    TextButton(onClick = {
                                        val pickingId = (record["id"] as Number).toLong()
                                        scope.launch {
                                            try {
                                                OfflineOutbox(this@MainActivity).queueAddressAssessment(pickingId, activeCompanyId ?: error("No active company."))
                                                status = "Address assessment saved to the offline outbox."
                                                detail = null
                                            } catch (error: Exception) {
                                                status = error.message ?: "Could not queue assessment."
                                            }
                                        }
                                    }) { Text("Queue risk check") }
                                }
                                TextButton(onClick = { detail = null }) { Text("Close") }
                            }
                        }
                    )
                }
            }
        }
    }
}
