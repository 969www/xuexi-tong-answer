#define BOOTSTRAP "webview"
#define IS_SDL2 0
#define IS_SDL3 0
#define PY2 0
#define ANDROID_LIBS_DIR "/root/workspace/xuexi_tong_answer/.buildozer/android/platform/build-arm64-v8a/build/libs_collections/xuexi_tong_answer/arm64-v8a:/root/workspace/xuexi_tong_answer/.buildozer/android/platform/build-arm64-v8a/build/bootstrap_builds/webview/obj/local/arm64-v8a"
#define JAVA_NAMESPACE "org.kivy.android"
#define JNI_NAMESPACE "org/kivy/android"
#define ACTIVITY_CLASS_NAME "org.kivy.android.PythonActivity"
#define ACTIVITY_CLASS_NAMESPACE "org/kivy/android/PythonActivity"
#define SERVICE_CLASS_NAME "org.kivy.android.PythonService"
JNIEnv *WebView_AndroidGetJNIEnv(void);
#define SDL_ANDROID_GetJNIEnv WebView_AndroidGetJNIEnv
