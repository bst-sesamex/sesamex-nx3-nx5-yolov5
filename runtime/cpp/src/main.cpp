/*******************************************************************************
 * Copyright (c) 2026, Black Sesame Technologies Inc.
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 ******************************************************************************/
#include <iostream>
#include <opencv2/opencv.hpp>
#include "bsnn_model_load.h"
//#include "drmshow.h"
#include "image_process.h"
#include "benchmark_timing.h"
#include <string.h>
#include <vector>
#include <algorithm>
#include <chrono>
#if defined(__ARM_NEON) || defined(__aarch64__)
#include <arm_neon.h>
#endif


using namespace std;

namespace {

inline void pack_hwc_to_planar_u8(const cv::Mat& img, std::vector<uchar>& input_buf)
{
    const int H = IMG_HEIGHT, W = IMG_WIDTH;
    const size_t plane = static_cast<size_t>(H) * W;
    cv::Mat cont = img.isContinuous() ? img : img.clone();
    uint8_t* p0 = input_buf.data();
    uint8_t* p1 = p0 + plane;
    uint8_t* p2 = p0 + 2 * plane;
    for (int i = 0; i < H; ++i) {
        const uint8_t* row = cont.ptr<uint8_t>(i);
        const size_t off = static_cast<size_t>(i) * W;
        int j = 0;
#if defined(__ARM_NEON) || defined(__aarch64__)
        for (; j + 16 <= W; j += 16) {
            uint8x16x3_t v = vld3q_u8(row + 3 * j);
            vst1q_u8(p0 + off + j, v.val[0]);
            vst1q_u8(p1 + off + j, v.val[1]);
            vst1q_u8(p2 + off + j, v.val[2]);
        }
#endif
        for (; j < W; ++j) {
            p0[off + j] = row[3 * j + 0];
            p1[off + j] = row[3 * j + 1];
            p2[off + j] = row[3 * j + 2];
        }
    }
}

}  // namespace

bsnn_ret_t run_inference(cv::Mat& img, BSNN_MODEL& bsnn_model, Timer& time, Timer& fps) {
    cv::Mat input_image;
    time.reset();
    fps.reset();
    preprocess(img, input_image);
    
    size_t input_img_len = 3 * IMG_HEIGHT * IMG_WIDTH;

    // 更改图片在内存中的存储方式为WHD
    std::vector<uchar> input_buf(input_img_len);
    pack_hwc_to_planar_u8(input_image, input_buf);
    cout << "-> preprocess time : " << time.elapsed() << endl;
    // step 2 模型推理
    time.reset();
    if (!bsnn_model.Run(input_buf.data(), input_img_len)) {
        return BSNN_ERR_FAIL;
    }
    
    bst_benchmark::print_engine_inference_stats(bsnn_model.engine_label(), bsnn_model.LastInferUs());
    
    // step 3 后处理
    time.reset();
    std::vector<ObjInfo> result;
    yolov5_process_output(bsnn_model, result);
    cout << "-> The number of objects detected: " << result.size() << endl;
    cout << "-> post process time : " << time.elapsed() << endl;

    draw_bboxes(img, result);

    //add save
    // cv::imwrite("./inferresult.jpg",img);
    bsnn_model.ReleaseOutputBuffer();

    return BSNN_SUCC;
}

// Benchmark: 10 warm-up runs, then n timed runs. Prints the median NPU run+wait time (ms, FPS = 1000 / ms)
// and the median end-to-end time (preprocess + run + postprocess, ms) on the monotonic clock.
static void run_benchmark(cv::Mat& img, BSNN_MODEL& bsnn_model, int n) {
    std::vector<double> infer_ms, e2e_ms;
    size_t input_img_len = 3 * IMG_HEIGHT * IMG_WIDTH;
    std::vector<uchar> input_buf(input_img_len);
    for (int it = 0; it < 10 + n; it++) {
        auto t0 = std::chrono::steady_clock::now();
        cv::Mat input_image;
        preprocess(img, input_image);
        pack_hwc_to_planar_u8(input_image, input_buf);
        if (!bsnn_model.Run(input_buf.data(), input_img_len)) return;
        double infer = bsnn_model.LastInferUs() / 1000.0;
        std::vector<ObjInfo> result;
        yolov5_process_output(bsnn_model, result);
        bsnn_model.ReleaseOutputBuffer();
        double e2e = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
        if (it >= 10) { infer_ms.push_back(infer); e2e_ms.push_back(e2e); }
    }
    std::sort(infer_ms.begin(), infer_ms.end());
    std::sort(e2e_ms.begin(), e2e_ms.end());
    double mi = infer_ms[infer_ms.size() / 2], me = e2e_ms[e2e_ms.size() / 2];
    printf("BENCH runs=%d median_infer_ms=%.3f fps=%.2f median_e2e_ms=%.3f\n", n, mi, 1000.0 / mi, me);
}

int main(int argc, char* argv[])
{
    std::string in_image_path = "./input.jpg";
    // std::string in_image_path = "./fad_video.avi";
    std::string bsnn_model_path = "./model";
    std::string out_image_path = "./inferresult.jpg";
    cv::Mat img;
    const char* engine_cli = nullptr;
    int bench_iters = 0;  // -n <N>: benchmark mode (median of N runs after 10 warm-up runs)

    for (int i = 1; i < argc; i++) {
        if (bst_bsnn::parse_engine_cli(argc, argv, i, &engine_cli)) {
            continue;
        } else if (strcmp(argv[i], "-i") == 0 && i + 1 < argc) {
            in_image_path = argv[++i];
        } else if (strcmp(argv[i], "-m") == 0 && i + 1 < argc) {
            bsnn_model_path = argv[++i];
        } else if (strcmp(argv[i], "-o") == 0 && i + 1 < argc) {
            out_image_path = argv[++i];
        } else if (strcmp(argv[i], "-n") == 0 && i + 1 < argc) {
            bench_iters = atoi(argv[++i]);
        }
    }

    // 兼容旧的参数解析方式 (如果没有使用 -i/-m/-o 标识)
    if (argc > 1 && argv[1][0] != '-') {
        if(2 <= argc) {
            in_image_path = argv[1];
        }
        if(3 <= argc) {
            bsnn_model_path = argv[2];
        }
    }

    const auto target_engine = bst_bsnn::resolve_target_engine(engine_cli);
    BSNN_MODEL bsnn_model(bsnn_model_path, 1, target_engine);
    if (!bsnn_model.model_init_succ_) {
        cerr << "Error: Model initialization failed" << endl;
        return -1;
    }

    Timer time, fps;
    bool executed = false;
    bsnn_ret_t ret = BSNN_SUCC;

    while (!executed)
    {
        // step 1 图片预处理
        //capture >> img;
        img = cv::imread(in_image_path);
        if(img.empty())
        {
            printf("img.empty = %d\n",img.empty());
            ret = BSNN_ERR_INPUT_INVALID;
            break;
            //capture.release();
            //capture.open(in_image_path);
            // continue;
        }
        
        ret = run_inference(img, bsnn_model, time, fps);
        if (ret != BSNN_SUCC) {
            break;
        }

        // Save result
        if (!out_image_path.empty()) {
            cv::imwrite(out_image_path, img);
            cout << "-> Saved result to: " << out_image_path << endl;
        }

        // printf("-> full flow FPS: %.2f\n", 1.0 / fps.elapsed() * 1000);
        //cv::Mat show_img;
        // cv::resize(img, show_img, cv::Size(1920, 1080));
        // cv::imshow("img", show_img);
        //cv::waitKey(1);
        if (bench_iters > 0) {
            run_benchmark(img, bsnn_model, bench_iters);
        }
        executed = true;
    }
    
    if (ret != BSNN_SUCC) {
        cerr << "Error: Program execution failed with code " << ret << endl;
        return -1;
    }

    printf("SUCCESS\n");
    return 0;
}