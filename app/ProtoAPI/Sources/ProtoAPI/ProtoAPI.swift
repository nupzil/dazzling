// The Swift Programming Language
// https://docs.swift.org/swift-book

import Foundation
import GRPCCore
import GRPCNIOTransportHTTP2
import NIO
import NIOPosix

@available(iOS 18.0, *)
public typealias AppTransport = HTTP2ClientTransport.Posix

@available(iOS 18.0, *)
public typealias TagServiceClient = PBTagService.Client<AppTransport>

@available(iOS 18.0, *)
public typealias GroupServiceClient = PBGroupService.Client<AppTransport>

@available(iOS 18.0, *)
public typealias MediaServiceClient = PBMediaService.Client<AppTransport>

@available(iOS 18.0, *)
public typealias MediaAnalyticsService = PBMediaAnalyticsService.Client<AppTransport>

public extension Error {
    var grpcDescription: String {
        if let status = self as? GRPCCore.Status {
            return """
            GRPC Error:
              code: \(status.code.rawValue) (\(status.code))
              message: \(status.message)
            """
        } else {
            return "Error: \(self)"
        }
    }
}

@available(iOS 18.0, *)
public actor GRPCClientManager {
    public static let shared = GRPCClientManager()

    private let GRPC_HOST = "192.168.50.2"
    private let GRPC_PORT: Int = 8080
//    private let GRPC_PORT: Int = 8001

    private var client: GRPCClient<AppTransport>?
    private var connectionTask: Task<Void, Error>?

    private let eventLoopGroup = MultiThreadedEventLoopGroup(numberOfThreads: NIO.System.coreCount)

    private init() {}

    private func ensureClient() async throws -> GRPCClient<AppTransport> {
        // 如果已经初始化过且连接任务未被取消，直接返回
        if let client = client, let task = connectionTask, !task.isCancelled {
            return client
        }

        // 3. 创建具体的 HTTP2 Transport
        let transport = try HTTP2ClientTransport.Posix(
            target: .dns(host: GRPC_HOST, port: GRPC_PORT),
            transportSecurity: .plaintext,
            eventLoopGroup: eventLoopGroup
        )

        let newClient = GRPCClient(transport: transport)

        // 4. 重要：启动连接生命周期循环。
        // gRPC Swift 2 要求必须调用此方法，底层连接才会真正建立。
        connectionTask = Task {
            try await newClient.runConnections()
        }

        client = newClient
        return newClient
    }

    /// 获取 gRPC 客户端（对外暴露，自动管理生命周期）
    public func withClient<T: Sendable>(_ block: @escaping (GRPCClient<AppTransport>) async throws -> T) async throws -> T {
        let client = try await ensureClient()
        return try await block(client)
    }

    public func shutdown() async {
        // 取消连接任务会自动关闭底层 Transport
        connectionTask?.cancel()
        connectionTask = nil
        client = nil

        // 关闭 NIO 线程池
        try? await eventLoopGroup.shutdownGracefully()
    }
}
