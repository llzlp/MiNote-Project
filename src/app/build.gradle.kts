plugins {
    id("com.android.application")
}

android {
    namespace = "net.micode.notes"
    compileSdk {
        version = release(37)
    }

    defaultConfig {
        applicationId = "net.micode.notes"
        minSdk = 24
        targetSdk = 33
        versionCode = 1
        versionName = "0.1"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }

    useLibrary("org.apache.http.legacy")

    lint {
        abortOnError = false
        checkReleaseBuilds = false
    }
}
