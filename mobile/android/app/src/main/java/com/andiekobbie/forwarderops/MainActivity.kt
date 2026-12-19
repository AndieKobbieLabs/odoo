package com.andiekobbie.forwarderops

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import com.andiekobbie.forwarderops.data.OdooApiFactory
import com.andiekobbie.forwarderops.data.SecureWorkspaceStore
import com.andiekobbie.forwarderops.ui.theme.ForwarderTheme
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    @OptIn(ExperimentalMaterial3Api::class)
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val store = SecureWorkspaceStore(this)
        setContent {
            ForwarderTheme {
                var baseUrl by remember { mutableStateOf(store.baseUrl() ?: BuildConfig.ODOO_BASE_URL) }
                var apiKey by remember { mutableStateOf("") }
                var connected by remember { mutableStateOf(false) }
                var mode by remember { mutableStateOf("warehouse") }
                var status by remember { mutableStateOf("Connect to your Odoo workspace.") }
                val scope = rememberCoroutineScope()

                Scaffold(topBar = { TopAppBar(title = { Text("Forwarder Operations") }) }) { padding ->
                    Column(Modifier.fillMaxSize().padding(padding).padding(16.dp)) {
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
                                        store.save(baseUrl, apiKey)
                                        val context = OdooApiFactory.create(baseUrl, apiKey).getContext(emptyMap())
                                        connected = true
                                        apiKey = ""
                                        status = "Connected. Workspace context loaded."
                                    } catch (error: Exception) {
                                        connected = false
                                        status = error.message ?: "Connection failed."
                                    }
                                }
                            },
                            enabled = baseUrl.startsWith("https://") && apiKey.isNotBlank(),
                            modifier = Modifier.fillMaxWidth()
                        ) { Text("Connect workspace") }
                        Spacer(Modifier.height(12.dp))
                        Text(status, style = MaterialTheme.typography.bodyMedium)
                        if (connected) {
                            Spacer(Modifier.height(24.dp))
                            SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
                                SegmentedButton(mode == "warehouse", { mode = "warehouse" },
                                    SegmentedButtonDefaults.itemShape(0, 2)) { Text("Warehouse") }
                                SegmentedButton(mode == "rider", { mode = "rider" },
                                    SegmentedButtonDefaults.itemShape(1, 2)) { Text("Rider") }
                            }
                            Spacer(Modifier.height(16.dp))
                            Text(if (mode == "warehouse") "Warehouse workspace" else "Rider workspace",
                                style = MaterialTheme.typography.titleLarge)
                            Text("Your role and company permissions are enforced by Odoo.")
                        }
                    }
                }
            }
        }
    }
}
