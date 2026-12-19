package com.andiekobbie.forwarderops.ui

import android.Manifest
import android.location.Location
import com.google.android.gms.location.LocationServices
import com.google.android.gms.location.Priority
import com.google.android.gms.tasks.CancellationTokenSource
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.LocalLifecycleOwner
import java.io.File
import java.io.FileOutputStream
import java.util.concurrent.Executors

@Composable
fun PodCameraScreen(
    onCaptured: (File, Double?, Double?) -> Unit,
    onCancel: () -> Unit
) {
    val context = LocalContext.current
    val lifecycleOwner = LocalLifecycleOwner.current
    val mainExecutor = remember { ContextCompat.getMainExecutor(context) }
    val cameraExecutor = remember { Executors.newSingleThreadExecutor() }
    val previewView = remember { PreviewView(context) }
    var cameraProvider by remember { mutableStateOf<ProcessCameraProvider?>(null) }
    var permitted by remember {
        mutableStateOf(ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) ==
            PackageManager.PERMISSION_GRANTED)
    }
    var capture by remember { mutableStateOf<ImageCapture?>(null) }
    var locationPermitted by remember {
        mutableStateOf(ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED ||
            ContextCompat.checkSelfPermission(context, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED)
    }
    var message by remember { mutableStateOf("Position the parcel or delivery evidence in frame.") }
    val permissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { permitted = it }
    val locationPermissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions()
    ) { results -> locationPermitted = results.values.any { it } }

    if (!permitted) {
        Column(Modifier.fillMaxWidth().padding(16.dp)) {
            Text("Camera permission is required to capture proof of delivery.")
            Button(onClick = { permissionLauncher.launch(Manifest.permission.CAMERA) }) {
                Text("Grant camera permission")
            }
            TextButton(onClick = onCancel) { Text("Cancel") }
        }
        return
    }


    LaunchedEffect(previewView, permitted) {
        if (permitted) {
            val providerFuture = ProcessCameraProvider.getInstance(context)
            providerFuture.addListener({
                val provider = providerFuture.get()
                val preview = Preview.Builder().build().also { it.setSurfaceProvider(previewView.surfaceProvider) }
                val imageCapture = ImageCapture.Builder()
                    .setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY).build()
                try {
                    provider.unbindAll()
                    provider.bindToLifecycle(lifecycleOwner, CameraSelector.DEFAULT_BACK_CAMERA, preview, imageCapture)
                    cameraProvider = provider
                    capture = imageCapture
                } catch (error: Exception) {
                    message = error.message ?: "Camera could not start."
                }
            }, mainExecutor)
        }
    }
    DisposableEffect(Unit) {
        onDispose {
            cameraProvider?.unbindAll()
            cameraExecutor.shutdown()
        }
    }

    Column(Modifier.fillMaxWidth().padding(12.dp)) {
        AndroidView(
            factory = { previewView },
            update = {},
            modifier = Modifier.fillMaxWidth().height(360.dp)
        )
        Spacer(Modifier.height(8.dp))
        Text(message, style = MaterialTheme.typography.bodySmall)
        if (!locationPermitted) {
            TextButton(onClick = {
                locationPermissionLauncher.launch(arrayOf(
                    Manifest.permission.ACCESS_FINE_LOCATION,
                    Manifest.permission.ACCESS_COARSE_LOCATION
                ))
            }) { Text("Allow location for delivery evidence") }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = {
                val activeCapture = capture ?: return@Button
                val output = File(context.cacheDir, "pod-${System.currentTimeMillis()}.jpg")
                val options = ImageCapture.OutputFileOptions.Builder(output).build()
                activeCapture.takePicture(options, cameraExecutor, object : ImageCapture.OnImageSavedCallback {
                    override fun onImageSaved(result: ImageCapture.OutputFileResults) {
                        try {
                            compressForUpload(output)
                            if (locationPermitted) {
                                val client = LocationServices.getFusedLocationProviderClient(context)
                                client.getCurrentLocation(
                                    Priority.PRIORITY_BALANCED_POWER_ACCURACY,
                                    CancellationTokenSource().token
                                ).addOnSuccessListener { location: Location? ->
                                    mainExecutor.execute { onCaptured(output, location?.latitude, location?.longitude) }
                                }.addOnFailureListener {
                                    mainExecutor.execute { onCaptured(output, null, null) }
                                }
                            } else {
                                mainExecutor.execute { onCaptured(output, null, null) }
                            }
                        } catch (error: Exception) {
                            mainExecutor.execute { message = error.message ?: "Image processing failed." }
                        }
                    }
                    override fun onError(error: ImageCaptureException) {
                        mainExecutor.execute { message = error.message ?: "Photo capture failed." }
                    }
                })
                message = "Capturing evidence…"
            }) { Text("Capture photo") }
            TextButton(onClick = onCancel) { Text("Cancel") }
        }
    }
}

private fun compressForUpload(file: File) {
    val options = BitmapFactory.Options().apply { inSampleSize = 2 }
    val source = BitmapFactory.decodeFile(file.absolutePath, options)
        ?: error("Captured image could not be decoded.")
    val width = 1280
    val scaled = if (source.width > width) {
        Bitmap.createScaledBitmap(source, width, (source.height * width.toFloat() / source.width).toInt(), true)
    } else source
    var quality = 88
    var bytes: ByteArray
    do {
        val stream = java.io.ByteArrayOutputStream()
        scaled.compress(Bitmap.CompressFormat.JPEG, quality, stream)
        bytes = stream.toByteArray()
        quality -= 8
    } while (bytes.size > 1_800_000 && quality >= 48)
    if (bytes.size > 2 * 1024 * 1024) error("Evidence remains too large after compression.")
    FileOutputStream(file, false).use { it.write(bytes) }
    if (scaled !== source) scaled.recycle()
    source.recycle()
}
