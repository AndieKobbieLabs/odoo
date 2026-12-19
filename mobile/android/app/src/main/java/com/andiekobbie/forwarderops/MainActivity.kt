package com.andiekobbie.forwarderops

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.andiekobbie.forwarderops.ui.theme.ForwarderTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            ForwarderTheme {
                var mode by remember { mutableStateOf("warehouse") }
                Scaffold(topBar = { TopAppBar(title = { Text("Operations") }) }) { padding ->
                    Column(Modifier.fillMaxSize().padding(padding).padding(16.dp)) {
                        SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
                            SegmentedButton(mode == "warehouse", { mode = "warehouse" },
                                SegmentedButtonDefaults.itemShape(0, 2)) { Text("Warehouse") }
                            SegmentedButton(mode == "rider", { mode = "rider" },
                                SegmentedButtonDefaults.itemShape(1, 2)) { Text("Rider") }
                        }
                        Spacer(Modifier.height(16.dp))
                        Text(if (mode == "warehouse") "Warehouse workspace" else "Rider workspace",
                            style = MaterialTheme.typography.titleLarge)
                        Spacer(Modifier.height(8.dp))
                        Text("Connect this native client to your Odoo workspace to load assigned operations.")
                        Spacer(Modifier.height(16.dp))
                        Text("The Odoo PWA remains in the repository as the source of UI patterns and workflow parity. This app renders native Compose screens.")
                    }
                }
            }
        }
    }
}
