
#include "cuda_runtime.h"
#include "device_launch_parameters.h"

#include <iostream>
#include <math.h>
#include <vector>
#include <fstream>

const double Mwidth = 1.0; // Размер сетки по ширине
const double Nheight = 1.0; // Размер сетки по высоте
const double mu0 = 1.2566370614e-6; // Примерное значение для mu0, магнитная постоянная (в H/m или T·m/A)
const double omega = 0.8; // Параметр релаксации для сетки u, возможно, потребуется настройка
const double eta = 0.8; // Параметр релаксации для сетки mu, возможно, потребуется настройка

const double jj0 = 100 / (Mwidth / 8) / (Nheight / 8); // Значение тока
const double u0 = 15; // Граничное значение

const double epsU = 1.e-7; // Значение ошибки для u
const double epsMu = 1.e-9; // Значение ошибки для Mu

bool writeVectorOfVectorsToFile(const std::vector<std::vector<double>>& vecOfVec, const std::string& filename)
/*Записывает двумерную сетку в текстовый файл
  vecOfVec: массив
  filename: текстовый файл, куда будет сохраняться результат
*/
{
    std::ofstream outFile(filename);
    if (!outFile) {
        std::cerr << "Cant to open the file: " << filename << std::endl;
        return false;
    }

    for (const auto& vec : vecOfVec) {
        for (const auto& elem : vec) {
            outFile << elem << " ";
        }
        outFile << "\n"; // Переход на новую строку после каждого вектора.
    }

    outFile.close();
    return true;
}

bool writeVectorOfVectorsToFile(const std::vector<double>& Grid, const std::string& filename)
{
    std::ofstream outFile(filename);
    if (!outFile) {
        std::cerr << "Cannot open the file: " << filename << std::endl;
        return false;
    }

    int M = Grid.size();

    for (int i = 0; i < M; i++) {
            outFile << Grid[i] << " "; // Записываем x через пробел
        outFile << "\n"; // Переход на новую строку после каждого вектора.
    }

    outFile.close();
    return true;
}

double ToFindMu(double B, double muIn)
{
    double mu00 = 1000;
    double muS = 5000;
    double Hs = 800;

    double H = B/muIn/mu0;
    
    //double mu_initial = 2000;
    //double mu_max = 8000;
    //double H_max = 50;
    //double H_sat = 200;

    double mu = mu00 + muS / (1 + (H/Hs) * (H/Hs));
    //double mu = 1 + (mu_initial - 1) * exp(-(H / H_max) * (H / H_max)) + (mu_max - mu_initial) * exp(-(H / H_max) * (H / H_max)) * (1 - exp(-H / H_sat));
    return mu;
}

double ToCountB(int i, int j, std::vector<double> hx, std::vector<double> hy, std::vector<std::vector<double>> u)
{
    double B;
    double ux = (u[i + 1][j + 1] - u[i][j + 1] + u[i + 1][j] - u[i][j]) / (2 * (hx[i + 1] - hx[i]));
    double uy = (u[i + 1][j + 1] - u[i + 1][j] + u[i][j + 1] - u[i][j]) / (2 * (hy[j + 1] - hy[j]));
    B = sqrt(ux * ux + uy * uy);
    return B;
}

std::vector<double> initializeGrid(double width, int count, int multiplier = 100)
/* Создание неравномерной сетки со сгущением в одной из точек по оси*/
{
    double condensation = 0.05; // Параметр сгущения

    std::vector<double> grid(0, 0); // Выделяю имя для сетки, пустая
    double current = 0; // Начальная координата X
    double conden = 0.5; // Если умножить на width, то получится координата точки сгущения

    const double start = (conden - condensation) * width / count; // Шаг сетки

    while (current <= width + start / 2)
    {
        grid.push_back(current);
        if (multiplier == 1)
            current += width / count;
        else if (current >= (conden - condensation) * width && current <= (conden + condensation) * width)
            current = current + start / multiplier; // Здесь сгущаем сетку
        else current = current + start;
    }
    return grid;
}

std::vector<std::vector<double>> initializeU(std::vector<double> gridX, std::vector<double> gridY, double u0)
/* Создает сетку для векторного потенциала на основе пространственной сетки, внутри задается правило для нулевого приближения */
{
    int N = gridY.size(); // Количество значений по оси Y
    int M = gridX.size(); // Количество значений по оси X

    std::vector<std::vector<double>> u(M, std::vector<double>(N, 0));

    for (int i = 0; i < M; i++)
    {
        for (int j = 0; j < N; j++)
        {
            //if (i > M / 2 && j < N / 2 + 1)
            //u[i][j] = 0;
            u[i][j] = u0 + 10 * sin(gridX[i] * (Mwidth - gridX[i])) * sin(gridY[j] * (Nheight - gridY[j]));
        }
    }

    return u;
}

std::vector<std::vector<double>> initializeMu(std::vector<double> gridX, std::vector<double> gridY, std::vector<std::vector<double>> u)
/* Создает сетку для значений магнитной проницаемости на основе пространственной сетки, внутри задается правило для нулевого приближения */
{
    int N = gridY.size() - 1; // Количество значений по оси Y
    int M = gridX.size() - 1; // Количество значений по оси X

    std::vector<std::vector<double>> Mu(M, std::vector<double>(N, 1));

    for (int i = 0; i < M; i++)
    {
        for (int j = 0; j < N; j++)
        {
            if (!(i <= M / 2 && j >= N / 2 + 1))
            {
                Mu[i][j] = ToFindMu(ToCountB(i, j, gridX, gridY, u), Mu[i][j]);
            }
            else
                Mu[i][j] = 1;
        }
    }

    return Mu;
}

std::vector<std::vector<double>> initializeJ(std::vector<double> gridX, std::vector<double> gridY, double j0 = 1)
/* 
    Создает сетку для тока на основе пространственной сетки, внутри задается кофигурация токов, 
    j: значение тока, которое равно в любой точке, где есть ток, в остальных ток равен нулю.
*/
{
    int N = gridY.size(); // Количество значений по оси Y
    int M = gridX.size(); // Количество значений по оси X

    std::vector<std::vector<double>> J(M, std::vector<double>(N, 0));

    //for (int i = 0; i < M; i++)
    //{
    //    if (!(gridX[i] >= 5.0 / 16.0 * Mwidth && gridX[i] <= 7.0 / 16.0 * Mwidth)) continue;
    //    for (int j = 0; j < N; j++)
    //    {
    //        if (gridY[j] >= 9.0 / 16.0 * Nheight && gridY[j] <= 11.0 / 16.0 * Nheight)
    //            J[i][j] = j0;
    //    }
    //}

    for (int i = 0; i < M; i++)
    {
        if (!(gridX[i] >= 9.0 / 16.0 * Mwidth && gridX[i] <= 11.0 / 16.0 * Mwidth)) continue;
        for (int j = 0; j < N; j++)
        {
            if (gridY[j] >= 5.0 / 16.0 * Nheight && gridY[j] <= 7.0 / 16.0 * Nheight)
                J[i][j] = j0;
        }
    }

    return J;
}

std::vector<std::vector<double>> initializeB(std::vector<double> gridX, std::vector<double> gridY, std::vector<std::vector<double>> u)
{
    int N = gridY.size(); // Количество значений по оси Y
    int M = gridX.size(); // Количество значений по оси X
    std::vector<std::vector<double>> B(M, std::vector<double>(N, 0));

    double hx, hy;
    double ux, uy;

    for (int i = 0; i < M - 1; i++)
    {
        hx = gridX[i + 1] - gridX[i];
        for (int j = 0; j < N - 1; j++)
        {
            hy = gridY[j + 1] - gridY[j];
            ux = (u[i + 1][j] - u[i][j]) / hx;
            uy = (u[i][j + 1] - u[i][j]) / hy;
            B[i][j] = sqrt(ux * ux + uy * uy);
        }
    }

    return B;
}

std::vector<std::vector<double>> ToDoExp(std::vector<double> gridX, std::vector<double> gridY)
/* Основной код моделирования */
{
    double alpha1, alpha2, alpha3, alpha4, F;

    std::vector<std::vector<double>> u = initializeU(gridX, gridY, u0);
    std::vector<std::vector<double>> Mu = initializeMu(gridX, gridY, u);
    std::vector<std::vector<double>> J = initializeJ(gridX, gridY, jj0);

    int M = gridX.size();
    int N = gridY.size();

    std::vector<int> l(0, 0);
    int k = -1, lTemp = 0;

    double n1, n2, n3, n4;
    double uTemp, MuTemp, error, errorMu;
    double uOld, MuOld;
    double MaxErrorU = 10000, MaxErrorMu = 10000;
    while (MaxErrorMu > epsMu)
    {
        MaxErrorMu = 0;
        MaxErrorU = 10000;
        lTemp = 0;
        while (MaxErrorU > epsU)
        {
            lTemp++;
            MaxErrorU = 0;
            for (int i = 1; i < M - 1; i++)
            {
                for (int j = 1; j < N - 1; j++)
                {
                    uOld = u[i][j];
                    n1 = 1 / Mu[i][j - 1];
                    n2 = 1 / Mu[i][j];
                    n3 = 1 / Mu[i - 1][j];
                    n4 = 1 / Mu[i - 1][j - 1];
                    alpha1 = (n1 * (gridY[j] - gridY[j - 1]) + n2 * (gridY[j + 1] - gridY[j])) / (gridX[i + 1] - gridX[i]);
                    alpha2 = (n3 * (gridX[i] - gridX[i - 1]) + n2 * (gridX[i + 1] - gridX[i])) / (gridY[j + 1] - gridY[j]);
                    alpha3 = (n4 * (gridY[j] - gridY[j - 1]) + n3 * (gridY[j + 1] - gridY[j])) / (gridX[i] - gridX[i - 1]);
                    alpha4 = (n4 * (gridX[i] - gridX[i - 1]) + n1 * (gridX[i + 1] - gridX[i])) / (gridY[j] - gridY[j - 1]);
                    F = -mu0 / 2 * (J[i + 1][j] * (gridX[i + 1] - gridX[i]) * (gridY[j] - gridY[j - 1]) + J[i + 1][j + 1] * (gridX[i + 1] - gridX[i]) * (gridY[j + 1] - gridY[j]) + J[i][j + 1] * (gridX[i] - gridX[i - 1]) * (gridY[j + 1] - gridY[j]) + J[i][j] * (gridX[i] - gridX[i - 1]) * (gridY[j] - gridY[j - 1]));
                    uTemp = (alpha1 * u[i + 1][j] + alpha2 * u[i][j + 1] + alpha3 * u[i - 1][j] + alpha4 * u[i][j - 1] + F) / (alpha1 + alpha2 + alpha3 + alpha4);
                    u[i][j] = (1 - omega) * u[i][j] + omega * uTemp;
                    error = abs(u[i][j] - uOld);
                    if (error > MaxErrorU)
                        MaxErrorU = error;
                }
            }
            std::cout << "UError = : " << MaxErrorU << std::endl;
        }
        l.push_back(lTemp);
        for (int i = 0; i < M - 2; i++)
        {
            for (int j = 0; j < N - 2; j++)
            {
                MuOld = 1 / Mu[i][j];

                if (!(i <= M / 2 && j >= N / 2 + 1))
                {
                    MuTemp = 1 / ToFindMu(ToCountB(i, j, gridX, gridY, u), Mu[i][j]);
                    Mu[i][j] = 1 / ((1 - eta) * MuOld + eta * MuTemp);
                }
                else
                    Mu[i][j] = 1;

                errorMu = abs(1 / Mu[i][j] - MuOld);
                if (errorMu > MaxErrorMu)
                    MaxErrorMu = errorMu;
            }
        }
        k++;
        std::cout << "NuError = : " << MaxErrorMu << std::endl;
    }
    std::cout << "k = : " << k << std::endl;
    std::cout << "l = [ ";
    for (int i = 0; i < l.size(); i++)
        std::cout << l[i] << ", " ;
    std::cout << "] " << std::endl;
    return u;
}

int main()
{
    int count = 50;
    int multiplier = 10;
    std::vector<double> gridX = initializeGrid(Mwidth, count, multiplier);
    std::vector<double> gridY = initializeGrid(Nheight, count, multiplier);
    std::vector<std::vector<double>> result = ToDoExp(gridX, gridY);
    writeVectorOfVectorsToFile(result, "potentials.txt");
    writeVectorOfVectorsToFile(initializeB(gridX, gridY, result), "BArray.txt");
    //writeVectorOfVectorsToFile(initializeU(gridX, gridY, u0), "potentials.txt");
    writeVectorOfVectorsToFile(initializeMu(gridX, gridY, result), "MuArray.txt");
    writeVectorOfVectorsToFile(initializeJ(gridX, gridY, jj0), "JArray.txt");
    writeVectorOfVectorsToFile(gridX, "coordinatesX.txt");
    writeVectorOfVectorsToFile(gridY, "coordinatesY.txt");
    printf("No problems!");
}

/*cudaError_t addWithCuda(int* c, const int* a, const int* b, unsigned int size);

__global__ void addKernel(int *c, const int *a, const int *b)
{
    int i = threadIdx.x;
    c[i] = a[i] + b[i];
}

int main()
{
    const int arraySize = 5;
    const int a[arraySize] = { 1, 2, 3, 4, 5 };
    const int b[arraySize] = { 10, 20, 30, 40, 50 };
    int c[arraySize] = { 0 };

    // Add vectors in parallel.
    cudaError_t cudaStatus = addWithCuda(c, a, b, arraySize);
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "addWithCuda failed!");
        return 1;
    }

    printf("{1,2,3,4,5} + {10,20,30,40,50} = {%d,%d,%d,%d,%d}\n",
        c[0], c[1], c[2], c[3], c[4]);

    // cudaDeviceReset must be called before exiting in order for profiling and
    // tracing tools such as Nsight and Visual Profiler to show complete traces.
    cudaStatus = cudaDeviceReset();
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "cudaDeviceReset failed!");
        return 1;
    }

    return 0;
}

// Helper function for using CUDA to add vectors in parallel.
cudaError_t addWithCuda(int *c, const int *a, const int *b, unsigned int size)
{
    int *dev_a = 0;
    int *dev_b = 0;
    int *dev_c = 0;
    cudaError_t cudaStatus;

    // Choose which GPU to run on, change this on a multi-GPU system.
    cudaStatus = cudaSetDevice(0);
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "cudaSetDevice failed!  Do you have a CUDA-capable GPU installed?");
        goto Error;
    }

    // Allocate GPU buffers for three vectors (two input, one output)    .
    cudaStatus = cudaMalloc((void**)&dev_c, size * sizeof(int));
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "cudaMalloc failed!");
        goto Error;
    }

    cudaStatus = cudaMalloc((void**)&dev_a, size * sizeof(int));
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "cudaMalloc failed!");
        goto Error;
    }

    cudaStatus = cudaMalloc((void**)&dev_b, size * sizeof(int));
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "cudaMalloc failed!");
        goto Error;
    }

    // Copy input vectors from host memory to GPU buffers.
    cudaStatus = cudaMemcpy(dev_a, a, size * sizeof(int), cudaMemcpyHostToDevice);
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "cudaMemcpy failed!");
        goto Error;
    }

    cudaStatus = cudaMemcpy(dev_b, b, size * sizeof(int), cudaMemcpyHostToDevice);
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "cudaMemcpy failed!");
        goto Error;
    }

    // Launch a kernel on the GPU with one thread for each element.
    addKernel<<<1, size>>>(dev_c, dev_a, dev_b);

    // Check for any errors launching the kernel
    cudaStatus = cudaGetLastError();
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "addKernel launch failed: %s\n", cudaGetErrorString(cudaStatus));
        goto Error;
    }
    
    // cudaDeviceSynchronize waits for the kernel to finish, and returns
    // any errors encountered during the launch.
    cudaStatus = cudaDeviceSynchronize();
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "cudaDeviceSynchronize returned error code %d after launching addKernel!\n", cudaStatus);
        goto Error;
    }

    // Copy output vector from GPU buffer to host memory.
    cudaStatus = cudaMemcpy(c, dev_c, size * sizeof(int), cudaMemcpyDeviceToHost);
    if (cudaStatus != cudaSuccess) {
        fprintf(stderr, "cudaMemcpy failed!");
        goto Error;
    }

Error:
    cudaFree(dev_c);
    cudaFree(dev_a);
    cudaFree(dev_b);
    
    return cudaStatus;
}
*/